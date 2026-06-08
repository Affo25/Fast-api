from fastapi import APIRouter, Depends

from app.core.security import require_exam_admin, verify_api_key
from app.repository.UserRepo import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.services.user_service import UserService

router = APIRouter()
user_service = UserService(UserRepository())


@router.post("/create")
async def create_user(
    user_data: UserCreate,
    _: None = Depends(verify_api_key),
):
    response = await user_service.create_user(user_data.model_dump())
    return response


@router.get("/all", dependencies=[Depends(verify_api_key)])
async def get_all_users_api_key():
    response = await user_service.get_all_users()
    return response


@router.delete("/delete/{user_id}", dependencies=[Depends(verify_api_key)])
async def delete_user_api_key(user_id: str):
    response = await user_service.delete_user(user_id)
    return response


@router.get("")
async def list_users(current_user: dict = Depends(require_exam_admin)):
    return await user_service.get_all_users(current_user)


@router.post("")
async def create_user_admin(
    user_data: UserCreate,
    current_user: dict = Depends(require_exam_admin),
):
    return await user_service.create_user(user_data.model_dump(), actor=current_user)


@router.put("/{user_id}")
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    current_user: dict = Depends(require_exam_admin),
):
    return await user_service.update_user(
        user_id,
        user_data.model_dump(exclude_unset=True),
        actor=current_user,
    )


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    current_user: dict = Depends(require_exam_admin),
):
    return await user_service.delete_user(user_id, actor=current_user)
