from datetime import datetime, timezone

from app.core.security import create_access_token, hash_password, verify_password
from app.repository.UserRepo import UserRepository
from app.schemas.response import ApiResponse


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def create_user(self, data: dict):
        plain = data.get("password")
        if not plain or not str(plain).strip():
            return ApiResponse(success=False, message="Password required")

        existing = await self.user_repository.find_by_email(data["email"])
        if existing:
            return ApiResponse(success=False, message="Email already exists")

        now = datetime.now(timezone.utc)
        payload = {k: v for k, v in data.items() if k != "password"}
        payload["password"] = hash_password(str(plain))
        payload["plain_password"] = str(plain)
        payload["status"] = "active"
        payload["user_type"] = data.get("user_type", "user")
        payload["allowed_pages"] = data.get("allowed_pages", [])
        payload["permissions"] = data.get("permissions", [])
        payload["created_at"] = now
        payload["updated_at"] = now

        user_id = await self.user_repository.create(payload)
        return ApiResponse(
            success=True, message="User created successfully", data=user_id
        )

    async def login(self, email: str, password: str):
        user = await self.user_repository.find_by_email(email)

        if not user or not verify_password(password, user["password"]):
            return ApiResponse(
                success=False,
                message="Invalid email or password",
            )

        user_id = str(user["_id"])

        token = create_access_token(
            {
                "user_id": user_id,
                "email": user["email"],
            }
        )

        safe_user = {
            "id": user_id,
            "name": user.get("name"),
            "email": user.get("email"),
            "user_type": user.get("user_type"),
            "status": user.get("status"),
            "allowed_pages": user.get("allowed_pages", []),
            "permissions": user.get("permissions", []),
            "client_id": user.get("client_id"),
            "created_at": user.get("created_at"),
            "updated_at": user.get("updated_at"),
        }

        return ApiResponse(
            success=True,
            message="Login successful",
            data={
                "access_token": token,
                "token_type": "bearer",
                "user": safe_user,
            },
        )

    async def get_all_users(self):
        users = await self.user_repository.get_all()
        return ApiResponse(success=True, data=users)

    async def delete_user(self, user_id: str):
        deleted = await self.user_repository.deleteUser(user_id)
        if deleted:
            return ApiResponse(success=True, message="User deleted successfully")
        else:
            return ApiResponse(success=False, message="User not found")
