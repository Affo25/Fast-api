from fastapi import APIRouter, Depends

from app.core.security import verify_api_key
from app.repository.UserRepo import UserRepository
from app.schemas.user import UserCreate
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

@router.post("/login",dependencies=[Depends(verify_api_key)])
def login(email:str, password:str):
    response = user_service.login(email, password)
    return response

@router.get("/all",dependencies=[Depends(verify_api_key)])
async def get_all_users():
    response = await user_service.get_all_users()
    return response


@router.delete("/delete/{user_id}",dependencies=[Depends(verify_api_key)])
async def delete_user(user_id: str):
    response = await user_service.delete_user(user_id)
    return response
