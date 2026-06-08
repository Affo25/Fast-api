import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.core.config import settings
from app.core.security import hash_password
from app.repository.ExamResultRepo import ExamResultRepository
from app.repository.ExamSubjectRepo import ExamSubjectRepository
from app.repository.ExamSubmissionRepo import ExamSubmissionRepository
from app.repository.ModelAnswerRepo import ModelAnswerRepository
from app.repository.UserRepo import UserRepository
from app.schemas.response import ApiResponse
from app.services.ai_service import check_theory_answers, generate_overall_feedback
from app.services.ocr_service import extract_text_from_pdf, parse_mcq_answers

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class ExamService:
    def __init__(self):
        self.subject_repo = ExamSubjectRepository()
        self.model_repo = ModelAnswerRepository()
        self.submission_repo = ExamSubmissionRepository()
        self.result_repo = ExamResultRepository()
        self.user_repo = UserRepository()
        self.upload_dir = PROJECT_ROOT / settings.UPLOAD_DIR
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    # ── Student Signup ─────────────────────────────────────────

    async def student_signup(self, data: dict):
        if await self.user_repo.find_by_email(data["email"]):
            return ApiResponse(success=False, message="Email already registered")

        now = datetime.now(timezone.utc)
        payload = {
            "name": data["name"],
            "email": data["email"],
            "password": hash_password(data["password"]),
            "plain_password": data["password"],
            "user_type": "user",
            "status": "active",
            "allowed_pages": ["exam-student"],
            "permissions": [],
            "created_at": now,
            "updated_at": now,
        }
        user_id = await self.user_repo.create(payload)
        return ApiResponse(
            success=True,
            message="Student registered successfully",
            data={"user_id": user_id, "email": data["email"]},
        )

    # ── Subjects ───────────────────────────────────────────────

    async def create_subject(self, data: dict, created_by: str):
        if await self.subject_repo.find_by_code(data["code"]):
            return ApiResponse(success=False, message="Subject code already exists")

        now = datetime.now(timezone.utc)
        payload = {**data, "status": "active", "created_by": created_by,
                   "created_at": now, "updated_at": now}
        subject_id = await self.subject_repo.create(payload)
        return ApiResponse(success=True, message="Subject created", data={"subject_id": subject_id})

    async def ensure_primary_subject(self):
        primary = settings.EXAM_PRIMARY_SUBJECT.strip()
        if not primary:
            return

        existing = await self.subject_repo.find_by_name(primary)
        if existing:
            return

        now = datetime.now(timezone.utc)
        await self.subject_repo.create({
            "name": primary,
            "code": "BLAW-101",
            "description": f"{primary} examinations",
            "status": "active",
            "created_by": "system",
            "created_at": now,
            "updated_at": now,
        })

    async def get_subjects(self):
        await self.ensure_primary_subject()
        subjects = await self.subject_repo.get_all()
        return ApiResponse(success=True, data=subjects)

    # ── Model Answers (Admin) ──────────────────────────────────

    async def create_model_answer(self, data: dict, created_by: str, pdf_path: str | None = None):
        subject = await self.subject_repo.find_by_id(data["subject_id"])
        if not subject:
            return ApiResponse(success=False, message="Subject not found")

        mcq_answers = data.get("mcq_answers") or {}
        if not mcq_answers and data.get("model_answer_text"):
            mcq_answers = parse_mcq_answers(data["model_answer_text"])

        now = datetime.now(timezone.utc)
        payload = {
            **data,
            "mcq_answers": mcq_answers,
            "pdf_path": pdf_path,
            "created_by": created_by,
            "created_at": now,
            "updated_at": now,
        }
        answer_id = await self.model_repo.create(payload)
        return ApiResponse(success=True, message="Model answer uploaded",
                           data={"model_answer_id": answer_id})

    async def get_model_answers(self, subject_id: str | None = None):
        if subject_id:
            answers = await self.model_repo.find_by_subject(subject_id)
        else:
            answers = await self.model_repo.get_all()
        return ApiResponse(success=True, data=answers)

    async def get_model_answer(self, answer_id: str):
        answer = await self.model_repo.find_by_id(answer_id)
        if not answer:
            return ApiResponse(success=False, message="Model answer not found")
        answer["_id"] = str(answer["_id"])
        return ApiResponse(success=True, data=answer)

    async def update_model_answer(self, answer_id: str, data: dict):
        existing = await self.model_repo.find_by_id(answer_id)
        if not existing:
            return ApiResponse(success=False, message="Model answer not found")

        subject_id = data.get("subject_id", existing.get("subject_id"))
        if subject_id:
            subject = await self.subject_repo.find_by_id(subject_id)
            if not subject:
                return ApiResponse(success=False, message="Subject not found")

        payload = {k: v for k, v in data.items() if v is not None}
        mcq_answers = payload.get("mcq_answers")
        if not mcq_answers and payload.get("model_answer_text"):
            mcq_answers = parse_mcq_answers(payload["model_answer_text"])
        if mcq_answers is not None:
            payload["mcq_answers"] = mcq_answers

        payload["updated_at"] = datetime.now(timezone.utc)
        await self.model_repo.update(answer_id, payload)
        updated = await self.model_repo.find_by_id(answer_id)
        updated["_id"] = str(updated["_id"])
        return ApiResponse(success=True, message="Model answer updated", data=updated)

    async def delete_model_answer(self, answer_id: str):
        existing = await self.model_repo.find_by_id(answer_id)
        if not existing:
            return ApiResponse(success=False, message="Model answer not found")
        deleted = await self.model_repo.delete(answer_id)
        if deleted:
            return ApiResponse(success=True, message="Model answer deleted")
        return ApiResponse(success=False, message="Delete failed")

    # ── Student PDF Upload ─────────────────────────────────────

    async def upload_submission(
        self, student: dict, subject_id: str, model_answer_id: str,
        title: str, file_bytes: bytes, filename: str,
    ):
        subject = await self.subject_repo.find_by_id(subject_id)
        if not subject:
            return ApiResponse(success=False, message="Subject not found")

        model = await self.model_repo.find_by_id(model_answer_id)
        if not model:
            return ApiResponse(success=False, message="Model answer not found")

        ext = Path(filename).suffix or ".pdf"
        saved_name = f"{uuid.uuid4().hex}{ext}"
        save_path = str(self.upload_dir / saved_name)
        with open(save_path, "wb") as f:
            f.write(file_bytes)

        now = datetime.now(timezone.utc)
        payload = {
            "student_id": student["_id"],
            "student_email": student.get("email"),
            "subject_id": subject_id,
            "model_answer_id": model_answer_id,
            "title": title,
            "pdf_path": save_path,
            "submission_type": "pdf_upload",
            "ocr_status": "pending",
            "check_status": "pending",
            "created_at": now,
            "updated_at": now,
        }
        submission_id = await self.submission_repo.create(payload)

        return ApiResponse(
            success=True,
            message="Paper uploaded successfully. Checking will run in the background.",
            data={"submission_id": submission_id, "check_status": "pending"},
        )

    async def submit_mcq_answer(
        self,
        student: dict,
        subject_id: str,
        model_answer_id: str,
        title: str,
        question_key: str,
        answer: str,
    ):
        subject = await self.subject_repo.find_by_id(subject_id)
        if not subject:
            return ApiResponse(success=False, message="Subject not found")

        model = await self.model_repo.find_by_id(model_answer_id)
        if not model:
            return ApiResponse(success=False, message="Model answer not found")

        model_mcq = model.get("mcq_answers") or {}
        if not model_mcq:
            return ApiResponse(success=False, message="This exam has no MCQ questions")

        q_key = question_key.strip().upper()
        if not q_key.startswith("Q"):
            q_key = f"Q{q_key.lstrip('Q')}"

        if q_key not in model_mcq:
            return ApiResponse(success=False, message=f"Question {q_key} not found in this exam")

        student_answer = answer.strip().upper()
        if len(student_answer) != 1 or student_answer not in "ABCDE":
            return ApiResponse(success=False, message="Answer must be A, B, C, D or E")

        now = datetime.now(timezone.utc)
        extracted_text = f"{q_key}: {student_answer}\n"
        payload = {
            "student_id": student["_id"],
            "student_email": student.get("email"),
            "subject_id": subject_id,
            "model_answer_id": model_answer_id,
            "title": title,
            "pdf_path": None,
            "extracted_text": extracted_text,
            "submission_type": "mcq_text",
            "ocr_status": "completed",
            "check_status": "pending",
            "created_at": now,
            "updated_at": now,
        }
        submission_id = await self.submission_repo.create(payload)

        return ApiResponse(
            success=True,
            message="Answer submitted successfully. Checking will run in the background.",
            data={"submission_id": submission_id, "check_status": "pending"},
        )

    # ── Exam Checking ──────────────────────────────────────────

    async def run_check_submission(self, submission_id: str):
        try:
            return await self.check_submission(submission_id)
        except Exception as exc:
            await self.submission_repo.update(submission_id, {
                "check_status": "failed",
                "error_message": str(exc),
                "updated_at": datetime.now(timezone.utc),
            })
            return ApiResponse(success=False, message=f"Check failed: {exc}")

    async def check_submission(self, submission_id: str):
        submission = await self.submission_repo.find_by_id(submission_id)
        if not submission:
            return ApiResponse(success=False, message="Submission not found")

        submission["_id"] = str(submission["_id"])

        await self.submission_repo.update(
            submission_id, {"check_status": "processing", "updated_at": datetime.now(timezone.utc)}
        )

        model = await self.model_repo.find_by_id(str(submission.get("model_answer_id", "")))
        if not model:
            await self.submission_repo.update(submission_id, {
                "check_status": "failed",
                "updated_at": datetime.now(timezone.utc),
            })
            return ApiResponse(success=False, message="Model answer not found")

        try:
            student_text = submission.get("extracted_text")
            if not student_text:
                pdf_path = self._resolve_pdf_path(submission.get("pdf_path"))
                if not pdf_path:
                    await self.submission_repo.update(submission_id, {
                        "check_status": "failed",
                        "updated_at": datetime.now(timezone.utc),
                    })
                    return ApiResponse(success=False, message="No answer text found")
                if not os.path.isfile(pdf_path):
                    await self.submission_repo.update(submission_id, {
                        "ocr_status": "failed",
                        "check_status": "failed",
                        "updated_at": datetime.now(timezone.utc),
                    })
                    return ApiResponse(success=False, message=f"PDF file not found: {pdf_path}")
                student_text = extract_text_from_pdf(pdf_path)
                await self.submission_repo.update(submission_id, {
                    "extracted_text": student_text,
                    "ocr_status": "completed" if student_text.strip() else "failed",
                    "updated_at": datetime.now(timezone.utc),
                })
        except Exception as e:
            await self.submission_repo.update(submission_id, {
                "ocr_status": "failed",
                "check_status": "failed",
                "updated_at": datetime.now(timezone.utc),
            })
            return ApiResponse(success=False, message=f"OCR failed: {str(e)}")

        if not (student_text or "").strip():
            student_text = ""

        model_mcq = model.get("mcq_answers") or parse_mcq_answers(model.get("model_answer_text", ""))
        student_mcq = parse_mcq_answers(student_text)

        mcq_results = []
        mcq_score = 0.0
        mcq_total = model.get("mcq_marks", 40.0)
        per_mcq = mcq_total / max(len(model_mcq), 1)

        for q_key, correct in model_mcq.items():
            student_ans = student_mcq.get(q_key)
            is_correct = student_ans == correct
            marks = per_mcq if is_correct else 0.0
            mcq_score += marks
            mcq_results.append({
                "question": q_key,
                "student_answer": student_ans,
                "correct_answer": correct,
                "is_correct": is_correct,
                "marks_awarded": round(marks, 2),
            })

        theory_questions = model.get("theory_questions", [])
        ai_theory = check_theory_answers(theory_questions, student_text)

        theory_results = []
        theory_score = 0.0
        for q in theory_questions:
            q_no = q.get("question_no", 0)
            ai_match = next((a for a in ai_theory if a.get("question_no") == q_no), None)
            awarded = ai_match.get("marks_awarded", 0) if ai_match else 0
            theory_score += awarded
            theory_results.append({
                "question_no": q_no,
                "question": q.get("question", ""),
                "student_answer": ai_match.get("student_answer", "") if ai_match else "",
                "model_answer": q.get("model_answer", ""),
                "marks_awarded": awarded,
                "max_marks": q.get("marks", 10),
                "ai_feedback": ai_match.get("ai_feedback", "") if ai_match else "",
                "manually_edited": False,
            })

        total_marks = model.get("total_marks", 100.0)
        total_score = round(mcq_score + theory_score, 2)
        percentage = round((total_score / total_marks) * 100, 2) if total_marks else 0
        feedback = generate_overall_feedback(mcq_score, theory_score, total_marks, theory_results)

        now = datetime.now(timezone.utc)
        result_payload = {
            "submission_id": submission_id,
            "student_id": submission["student_id"],
            "subject_id": submission["subject_id"],
            "model_answer_id": submission["model_answer_id"],
            "mcq_results": mcq_results,
            "theory_results": theory_results,
            "mcq_score": round(mcq_score, 2),
            "theory_score": round(theory_score, 2),
            "total_score": total_score,
            "total_marks": total_marks,
            "percentage": percentage,
            "overall_feedback": feedback,
            "status": "auto",
            "checked_by": "system",
            "created_at": now,
            "updated_at": now,
        }

        existing = await self.result_repo.find_by_submission(submission_id)
        if existing:
            await self.result_repo.update(str(existing["_id"]), result_payload)
            result_id = str(existing["_id"])
        else:
            result_id = await self.result_repo.create(result_payload)

        await self.submission_repo.update(submission_id, {
            "check_status": "completed",
            "updated_at": now,
        })

        result_payload["result_id"] = result_id
        return ApiResponse(success=True, message="Exam checked successfully", data=result_payload)

    def _resolve_pdf_path(self, pdf_path: str | None) -> str | None:
        if not pdf_path:
            return None
        path = Path(pdf_path)
        if path.is_file():
            return str(path)
        resolved = PROJECT_ROOT / pdf_path
        if resolved.is_file():
            return str(resolved)
        alt = self.upload_dir / Path(pdf_path).name
        if alt.is_file():
            return str(alt)
        return str(path if path.is_absolute() else resolved)

    async def _enrich_submission(self, submission: dict) -> dict:
        enriched = dict(submission)
        enriched["_id"] = str(submission["_id"])

        try:
            result = await self.result_repo.find_by_submission(enriched["_id"])
            if result:
                enriched["result_id"] = str(result["_id"])
        except Exception:
            pass

        student_id = submission.get("student_id")
        if student_id:
            try:
                student = await self.user_repo.find_by_id(str(student_id))
                if student:
                    enriched["student_name"] = student.get("name")
            except Exception:
                pass

        subject_id = submission.get("subject_id")
        if subject_id:
            try:
                subject = await self.subject_repo.find_by_id(str(subject_id))
                if subject:
                    enriched["subject_name"] = subject.get("name")
            except Exception:
                pass

        return enriched

    async def get_all_submissions(self):
        subs = await self.submission_repo.get_all()
        enriched = [await self._enrich_submission(s) for s in subs]
        return ApiResponse(success=True, data=enriched)

    async def _enrich_result(self, result: dict) -> dict:
        enriched = dict(result)
        enriched["_id"] = str(result["_id"])

        student_id = result.get("student_id")
        if student_id:
            try:
                student = await self.user_repo.find_by_id(student_id)
                if student:
                    enriched["student_name"] = student.get("name")
                    enriched["student_email"] = student.get("email")
            except Exception:
                pass

        subject_id = result.get("subject_id")
        if subject_id:
            try:
                subject = await self.subject_repo.find_by_id(subject_id)
                if subject:
                    enriched["subject_name"] = subject.get("name")
            except Exception:
                pass

        submission_id = result.get("submission_id")
        if submission_id:
            try:
                submission = await self.submission_repo.find_by_id(submission_id)
                if submission:
                    enriched["exam_title"] = submission.get("title")
                    enriched["submission_type"] = submission.get("submission_type", "pdf")
            except Exception:
                pass

        model_answer_id = result.get("model_answer_id")
        if model_answer_id:
            try:
                model = await self.model_repo.find_by_id(model_answer_id)
                if model:
                    enriched["model_answer_title"] = model.get("title")
                    enriched["model_answer_text"] = model.get("model_answer_text")
            except Exception:
                pass

        return enriched

    async def get_student_results(self, student_id: str):
        results = await self.result_repo.find_by_student(student_id)
        enriched = [await self._enrich_result(r) for r in results]
        return ApiResponse(success=True, data=enriched)

    async def get_result(self, result_id: str):
        result = await self.result_repo.find_by_id(result_id)
        if not result:
            return ApiResponse(success=False, message="Result not found")
        enriched = await self._enrich_result(result)
        return ApiResponse(success=True, data=enriched)

    async def get_all_results(self):
        results = await self.result_repo.get_all()
        enriched = [await self._enrich_result(r) for r in results]
        return ApiResponse(success=True, data=enriched)

    async def delete_result(self, result_id: str):
        existing = await self.result_repo.find_by_id(result_id)
        if not existing:
            return ApiResponse(success=False, message="Result not found")
        deleted = await self.result_repo.delete(result_id)
        if deleted:
            return ApiResponse(success=True, message="Result deleted successfully")
        return ApiResponse(success=False, message="Delete failed")

    async def manual_edit_result(self, result_id: str, data: dict):
        result = await self.result_repo.find_by_id(result_id)
        if not result:
            return ApiResponse(success=False, message="Result not found")

        update = {k: v for k, v in data.items() if v is not None}
        if "theory_results" in update:
            update["theory_results"] = update["theory_results"]
            theory_score = sum(r.get("marks_awarded", 0) for r in update["theory_results"])
            update["theory_score"] = theory_score

        if "mcq_score" in update or "theory_score" in update:
            mcq = update.get("mcq_score", result.get("mcq_score", 0))
            theory = update.get("theory_score", result.get("theory_score", 0))
            total_marks = result.get("total_marks", 100)
            update["total_score"] = update.get("total_score", mcq + theory)
            update["percentage"] = round((update["total_score"] / total_marks) * 100, 2)

        update["status"] = "manually_edited"
        update["checked_by"] = "admin"
        update["updated_at"] = datetime.now(timezone.utc)

        await self.result_repo.update(result_id, update)
        return ApiResponse(success=True, message="Result updated manually")
