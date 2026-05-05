from fastapi import APIRouter

from app.repository.UserRepo import UserRepository
from app.schemas.user import UserLogin
from app.services.user_service import UserService

router = APIRouter()
user_service = UserService(UserRepository())


@router.post("/login")
async def login(credentials: UserLogin):
    return await user_service.login(credentials.email, credentials.password)
