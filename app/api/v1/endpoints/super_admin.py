from fastapi import APIRouter, Depends
from typing import Literal

from app.core.security import require_super_admin
from app.schemas.school import SchoolCreate, SchoolUpdate, SubscriptionCreate
from app.services.school_service import SchoolService

router = APIRouter()
school_service = SchoolService()


# ── Dashboard ──────────────────────────────────────────────────

@router.get("/dashboard")
async def dashboard(current_user: dict = Depends(require_super_admin)):
    return await school_service.get_dashboard()


# ── School CRUD ────────────────────────────────────────────────

@router.post("/schools")
async def create_school(
    data: SchoolCreate,
    current_user: dict = Depends(require_super_admin),
):
    return await school_service.create_school(
        data.model_dump(), created_by=current_user["_id"]
    )


@router.get("/schools")
async def list_schools(current_user: dict = Depends(require_super_admin)):
    return await school_service.get_all_schools()


@router.get("/schools/monitor")
async def monitor_schools(current_user: dict = Depends(require_super_admin)):
    return await school_service.monitor_schools()


@router.get("/schools/{school_id}")
async def get_school(
    school_id: str,
    current_user: dict = Depends(require_super_admin),
):
    return await school_service.get_school(school_id)


@router.put("/schools/{school_id}")
async def update_school(
    school_id: str,
    data: SchoolUpdate,
    current_user: dict = Depends(require_super_admin),
):
    return await school_service.update_school(school_id, data.model_dump())


@router.delete("/schools/{school_id}")
async def delete_school(
    school_id: str,
    current_user: dict = Depends(require_super_admin),
):
    return await school_service.delete_school(school_id)


# ── Activate / Deactivate / Suspend ───────────────────────────

@router.patch("/schools/{school_id}/status")
async def change_school_status(
    school_id: str,
    status: Literal["active", "inactive", "suspended"],
    current_user: dict = Depends(require_super_admin),
):
    return await school_service.set_school_status(school_id, status)


# ── Subscription Management ───────────────────────────────────

@router.post("/schools/{school_id}/subscriptions")
async def add_subscription(
    school_id: str,
    data: SubscriptionCreate,
    current_user: dict = Depends(require_super_admin),
):
    return await school_service.add_subscription(school_id, data.model_dump())


@router.get("/schools/{school_id}/subscriptions")
async def get_subscriptions(
    school_id: str,
    current_user: dict = Depends(require_super_admin),
):
    return await school_service.get_subscriptions(school_id)
