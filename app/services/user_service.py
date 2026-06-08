from datetime import datetime, timezone

from app.core.security import create_access_token, hash_password, verify_password
from app.repository.UserRepo import UserRepository
from app.schemas.response import ApiResponse

def sanitize_user(user: dict) -> dict:
    user_id = str(user.get("_id") or user.get("id", ""))
    return {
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


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def _actor_can_manage_super_admin(self, actor: dict | None) -> bool:
        return (actor or {}).get("user_type") == "superAdmin"

    def _validate_actor_permissions(
        self,
        actor: dict | None,
        target: dict | None = None,
        data: dict | None = None,
    ) -> ApiResponse | None:
        if self._actor_can_manage_super_admin(actor):
            return None

        if target and target.get("user_type") == "superAdmin":
            return ApiResponse(
                success=False,
                message="You cannot manage Super Admin accounts",
            )

        requested_type = (data or {}).get("user_type")
        if requested_type == "superAdmin":
            return ApiResponse(
                success=False,
                message="You cannot assign Super Admin role",
            )

        return None

    async def create_user(self, data: dict, actor: dict | None = None):
        denied = self._validate_actor_permissions(actor, data=data)
        if denied:
            return denied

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
        payload["status"] = data.get("status", "active")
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

        stored_hash = user.get("password") or user.get("password_hash")
        if not user or not stored_hash or not verify_password(password, stored_hash):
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

    async def get_all_users(self, actor: dict | None = None):
        users = await self.user_repository.get_all()
        if not self._actor_can_manage_super_admin(actor):
            users = [user for user in users if user.get("user_type") != "superAdmin"]
        safe_users = [sanitize_user(user) for user in users]
        return ApiResponse(success=True, data=safe_users)

    async def update_user(self, user_id: str, data: dict, actor: dict | None = None):
        existing = await self.user_repository.find_by_id(user_id)
        if not existing:
            return ApiResponse(success=False, message="User not found")

        denied = self._validate_actor_permissions(actor, target=existing, data=data)
        if denied:
            return denied

        if "email" in data and data["email"] != existing.get("email"):
            email_taken = await self.user_repository.find_by_email(data["email"])
            if email_taken:
                return ApiResponse(success=False, message="Email already exists")

        now = datetime.now(timezone.utc)
        payload = {k: v for k, v in data.items() if v is not None and k != "password"}

        plain = data.get("password")
        if plain and str(plain).strip():
            payload["password"] = hash_password(str(plain))
            payload["plain_password"] = str(plain)

        payload["updated_at"] = now

        updated = await self.user_repository.update(user_id, payload)
        if not updated:
            return ApiResponse(success=False, message="User not found")

        user = await self.user_repository.find_by_id(user_id)
        return ApiResponse(
            success=True,
            message="User updated successfully",
            data=sanitize_user(user),
        )

    async def delete_user(self, user_id: str, actor: dict | None = None):
        existing = await self.user_repository.find_by_id(user_id)
        if not existing:
            return ApiResponse(success=False, message="User not found")

        denied = self._validate_actor_permissions(actor, target=existing)
        if denied:
            return denied

        deleted = await self.user_repository.deleteUser(user_id)
        if deleted:
            return ApiResponse(success=True, message="User deleted successfully")
        else:
            return ApiResponse(success=False, message="User not found")
