from fastapi import APIRouter, HTTPException
from app.services.user_service import UserService
from app.repository.UserRepo import UserRepository

router = APIRouter()
user_service = UserService(UserRepository())

@router.post("/create")
async def create_user(user_data: dict):
    response = await user_service.create_user(user_data)
    return response  