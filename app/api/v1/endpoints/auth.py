from fastapi import APIRouter

from app.repository.UserRepo import UserRepository
from app.schemas.user import UserLogin, UserRegister
from app.services.user_service import UserService

router = APIRouter()
user_service = UserService(UserRepository())


@router.post("/register")
async def register(data: UserRegister):
    payload = data.model_dump(mode="json")
    payload["user_type"] = "user"
    return await user_service.create_user(payload)


@router.post("/login")
async def login(credentials: UserLogin):
    return await user_service.login(credentials.email, credentials.password)
