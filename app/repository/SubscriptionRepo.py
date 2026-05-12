from app.repository.BaseRepo import BaseRepo
from app.core.database import db


class SubscriptionRepository(BaseRepo):
    def __init__(self):
        super().__init__(db["subscriptions"])

    async def find_by_school(self, school_id: str):
        subs = []
        async for sub in self.collection.find({"school_id": school_id}).sort(
            "created_at", -1
        ):
            sub["_id"] = str(sub["_id"])
            subs.append(sub)
        return subs

    async def find_active_by_school(self, school_id: str):
        return await self.collection.find_one(
            {"school_id": school_id, "status": "active"}
        )

    async def update(self, sub_id: str, data: dict):
        obj_id = self.to_object_id(sub_id)
        result = await self.collection.update_one(
            {"_id": obj_id}, {"$set": data}
        )
        return result.modified_count > 0
