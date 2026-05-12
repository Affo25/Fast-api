from datetime import datetime, timezone

from app.core.security import hash_password
from app.repository.SchoolRepo import SchoolRepository
from app.repository.SubscriptionRepo import SubscriptionRepository
from app.repository.UserRepo import UserRepository
from app.schemas.response import ApiResponse


class SchoolService:
    def __init__(self):
        self.school_repo = SchoolRepository()
        self.subscription_repo = SubscriptionRepository()
        self.user_repo = UserRepository()

    # ── Dashboard ──────────────────────────────────────────────

    async def get_dashboard(self):
        total = await self.school_repo.count_all()
        active = await self.school_repo.count_by_status("active")
        inactive = await self.school_repo.count_by_status("inactive")
        suspended = await self.school_repo.count_by_status("suspended")

        return ApiResponse(
            success=True,
            message="Dashboard loaded",
            data={
                "total_schools": total,
                "active_schools": active,
                "inactive_schools": inactive,
                "suspended_schools": suspended,
            },
        )

    # ── Onboard School ─────────────────────────────────────────

    async def create_school(self, data: dict, created_by: str):
        if await self.school_repo.find_by_code(data["code"]):
            return ApiResponse(success=False, message="School code already exists")

        if await self.school_repo.find_by_subdomain(data["subdomain"]):
            return ApiResponse(success=False, message="Subdomain already taken")

        if await self.school_repo.find_by_email(data["email"]):
            return ApiResponse(success=False, message="School email already exists")

        now = datetime.now(timezone.utc)

        admin_email = data.pop("admin_email")
        admin_name = data.pop("admin_name")
        admin_password = data.pop("admin_password")

        if await self.user_repo.find_by_email(admin_email):
            return ApiResponse(
                success=False, message="Admin email already registered"
            )

        school_payload = {
            **data,
            "status": "active",
            "subscription_status": "trial",
            "created_by": created_by,
            "created_at": now,
            "updated_at": now,
        }
        school_id = await self.school_repo.create(school_payload)

        admin_payload = {
            "name": admin_name,
            "email": admin_email,
            "password": hash_password(admin_password),
            "plain_password": admin_password,
            "user_type": "admin",
            "status": "active",
            "client_id": school_id,
            "allowed_pages": [],
            "permissions": [],
            "created_at": now,
            "updated_at": now,
        }
        admin_user_id = await self.user_repo.create(admin_payload)

        await self.school_repo.update(
            school_id, {"admin_user_id": admin_user_id}
        )

        return ApiResponse(
            success=True,
            message="School onboarded successfully",
            data={
                "school_id": school_id,
                "admin_user_id": admin_user_id,
                "admin_email": admin_email,
                "subdomain": data["subdomain"],
            },
        )

    # ── List / Get ─────────────────────────────────────────────

    async def get_all_schools(self):
        schools = await self.school_repo.get_all()
        return ApiResponse(success=True, data=schools)

    async def get_school(self, school_id: str):
        school = await self.school_repo.find_by_id(school_id)
        if not school:
            return ApiResponse(success=False, message="School not found")
        school["_id"] = str(school["_id"])
        return ApiResponse(success=True, data=school)

    # ── Update School ──────────────────────────────────────────

    async def update_school(self, school_id: str, data: dict):
        school = await self.school_repo.find_by_id(school_id)
        if not school:
            return ApiResponse(success=False, message="School not found")

        update_data = {k: v for k, v in data.items() if v is not None}
        update_data["updated_at"] = datetime.now(timezone.utc)

        await self.school_repo.update(school_id, update_data)
        return ApiResponse(success=True, message="School updated successfully")

    # ── Delete School ──────────────────────────────────────────

    async def delete_school(self, school_id: str):
        deleted = await self.school_repo.deleteUser(school_id)
        if deleted:
            return ApiResponse(success=True, message="School removed successfully")
        return ApiResponse(success=False, message="School not found")

    # ── Activate / Deactivate / Suspend ────────────────────────

    async def set_school_status(self, school_id: str, new_status: str):
        school = await self.school_repo.find_by_id(school_id)
        if not school:
            return ApiResponse(success=False, message="School not found")

        await self.school_repo.update(
            school_id,
            {"status": new_status, "updated_at": datetime.now(timezone.utc)},
        )
        return ApiResponse(
            success=True,
            message=f"School {new_status} successfully",
        )

    # ── Subscription Management ────────────────────────────────

    async def add_subscription(self, school_id: str, data: dict):
        school = await self.school_repo.find_by_id(school_id)
        if not school:
            return ApiResponse(success=False, message="School not found")

        now = datetime.now(timezone.utc)
        sub_payload = {
            **data,
            "school_id": school_id,
            "status": "active",
            "created_at": now,
            "updated_at": now,
        }
        sub_id = await self.subscription_repo.create(sub_payload)

        await self.school_repo.update(
            school_id,
            {
                "subscription_plan": data["plan"],
                "subscription_status": "active",
                "subscription_start": data["start_date"],
                "subscription_end": data["end_date"],
                "updated_at": now,
            },
        )

        return ApiResponse(
            success=True,
            message="Subscription added successfully",
            data={"subscription_id": sub_id},
        )

    async def get_subscriptions(self, school_id: str):
        subs = await self.subscription_repo.find_by_school(school_id)
        return ApiResponse(success=True, data=subs)

    # ── Real-Time Monitoring (school list with stats) ──────────

    async def monitor_schools(self):
        schools = await self.school_repo.get_all()
        summary = []
        for s in schools:
            summary.append(
                {
                    "id": s["_id"],
                    "name": s.get("name"),
                    "code": s.get("code"),
                    "subdomain": s.get("subdomain"),
                    "status": s.get("status"),
                    "subscription_plan": s.get("subscription_plan"),
                    "subscription_status": s.get("subscription_status"),
                    "subscription_end": s.get("subscription_end"),
                    "max_students": s.get("max_students"),
                    "max_staff": s.get("max_staff"),
                }
            )
        return ApiResponse(success=True, data=summary)
