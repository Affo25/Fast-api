from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, UploadFile

from app.core.security import require_student
from app.schemas.exam import StudentMcqSubmit, StudentSignup
from app.schemas.response import ApiResponse
from app.services.exam_service import ExamService

router = APIRouter()
exam_service = ExamService()


@router.post("/signup")
async def student_signup(data: StudentSignup):
    return await exam_service.student_signup(data.model_dump())


@router.get("/subjects")
async def list_subjects(current_user: dict = Depends(require_student)):
    return await exam_service.get_subjects()


@router.get("/model-answers/{subject_id}")
async def list_model_answers(
    subject_id: str,
    current_user: dict = Depends(require_student),
):
    return await exam_service.get_model_answers(subject_id)


@router.post("/upload")
async def upload_paper(
    background_tasks: BackgroundTasks,
    subject_id: str = Form(...),
    model_answer_id: str = Form(...),
    title: str = Form(...),
    file: UploadFile = File(...),
    current_user: dict = Depends(require_student),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        return ApiResponse(success=False, message="Only PDF files are supported")

    try:
        content = await file.read()
        result = await exam_service.upload_submission(
            student=current_user,
            subject_id=subject_id,
            model_answer_id=model_answer_id,
            title=title,
            file_bytes=content,
            filename=file.filename,
        )
        if result.success and result.data:
            submission_id = result.data.get("submission_id")
            if submission_id:
                background_tasks.add_task(exam_service.run_check_submission, submission_id)
        return result
    except Exception as exc:
        return ApiResponse(success=False, message=f"Upload failed: {exc}")


@router.post("/submit-mcq")
async def submit_mcq_answer(
    background_tasks: BackgroundTasks,
    data: StudentMcqSubmit,
    current_user: dict = Depends(require_student),
):
    try:
        result = await exam_service.submit_mcq_answer(
            student=current_user,
            subject_id=data.subject_id,
            model_answer_id=data.model_answer_id,
            title=data.title,
            question_key=data.question_key,
            answer=data.answer,
        )
        if result.success and result.data:
            submission_id = result.data.get("submission_id")
            if submission_id:
                background_tasks.add_task(exam_service.run_check_submission, submission_id)
        return result
    except Exception as exc:
        return ApiResponse(success=False, message=f"Submit failed: {exc}")


@router.get("/results")
async def my_results(current_user: dict = Depends(require_student)):
    return await exam_service.get_student_results(current_user["_id"])


@router.get("/results/{result_id}")
async def get_my_result(
    result_id: str,
    current_user: dict = Depends(require_student),
):
    result = await exam_service.get_result(result_id)
    if result.success and result.data:
        if result.data.get("student_id") != current_user["_id"]:
            return {"success": False, "message": "Access denied"}
    return result
