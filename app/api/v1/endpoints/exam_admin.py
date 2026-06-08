from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.core.security import require_exam_admin
from app.schemas.exam import ExamSubjectCreate, ManualResultEdit, ModelAnswerCreate, ModelAnswerUpdate
from app.services.exam_service import ExamService

router = APIRouter()
exam_service = ExamService()


@router.post("/subjects")
async def create_subject(
    data: ExamSubjectCreate,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.create_subject(
        data.model_dump(), created_by=current_user["_id"]
    )


@router.get("/subjects")
async def list_subjects(current_user: dict = Depends(require_exam_admin)):
    return await exam_service.get_subjects()


@router.post("/model-answers")
async def upload_model_answer(
    data: ModelAnswerCreate,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.create_model_answer(
        data.model_dump(), created_by=current_user["_id"]
    )


@router.post("/model-answers/upload-pdf")
async def upload_model_answer_pdf(
    subject_id: str = Form(...),
    title: str = Form(...),
    exam_type: str = Form("mixed"),
    total_marks: float = Form(100),
    mcq_marks: float = Form(40),
    theory_marks: float = Form(60),
    file: UploadFile = File(...),
    current_user: dict = Depends(require_exam_admin),
):
    from app.services.ocr_service import extract_text_from_pdf
    import os, uuid
    from pathlib import Path
    from app.core.config import settings

    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    ext = Path(file.filename or "model.pdf").suffix
    save_path = os.path.join(settings.UPLOAD_DIR, f"model_{uuid.uuid4().hex}{ext}")
    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    text = extract_text_from_pdf(save_path)
    data = {
        "subject_id": subject_id,
        "title": title,
        "exam_type": exam_type,
        "model_answer_text": text,
        "total_marks": total_marks,
        "mcq_marks": mcq_marks,
        "theory_marks": theory_marks,
        "theory_questions": [],
    }
    return await exam_service.create_model_answer(
        data, created_by=current_user["_id"], pdf_path=save_path
    )


@router.get("/model-answers")
async def list_model_answers(
    subject_id: str | None = None,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.get_model_answers(subject_id)


@router.get("/model-answers/{answer_id}")
async def get_model_answer(
    answer_id: str,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.get_model_answer(answer_id)


@router.put("/model-answers/{answer_id}")
async def update_model_answer(
    answer_id: str,
    data: ModelAnswerUpdate,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.update_model_answer(
        answer_id, data.model_dump(exclude_unset=True)
    )


@router.delete("/model-answers/{answer_id}")
async def delete_model_answer(
    answer_id: str,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.delete_model_answer(answer_id)


@router.get("/submissions")
async def list_submissions(current_user: dict = Depends(require_exam_admin)):
    return await exam_service.get_all_submissions()


@router.get("/results")
async def list_results(current_user: dict = Depends(require_exam_admin)):
    return await exam_service.get_all_results()


@router.get("/results/{result_id}")
async def get_result(
    result_id: str,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.get_result(result_id)


@router.put("/results/{result_id}")
async def edit_result(
    result_id: str,
    data: ManualResultEdit,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.manual_edit_result(result_id, data.model_dump())


@router.delete("/results/{result_id}")
async def delete_result(
    result_id: str,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.delete_result(result_id)


@router.post("/check/{submission_id}")
async def recheck_submission(
    submission_id: str,
    current_user: dict = Depends(require_exam_admin),
):
    return await exam_service.check_submission(submission_id)
