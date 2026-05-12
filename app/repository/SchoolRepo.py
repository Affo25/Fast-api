from app.repository.BaseRepo import BaseRepo
from app.core.database import db


class SchoolRepository(BaseRepo):
    def __init__(self):
        super().__init__(db["schools"])

    async def find_by_email(self, email: str):
        return await self.collection.find_one({"email": email})

    async def find_by_code(self, code: str):
        return await self.collection.find_one({"code": code})

    async def find_by_subdomain(self, subdomain: str):
        return await self.collection.find_one({"subdomain": subdomain})

    async def update(self, school_id: str, data: dict):
        obj_id = self.to_object_id(school_id)
        result = await self.collection.update_one(
            {"_id": obj_id}, {"$set": data}
        )
        return result.modified_count > 0

    async def count_by_status(self, status: str) -> int:
        return await self.collection.count_documents({"status": status})

    async def count_all(self) -> int:
        return await self.collection.count_documents({})

    async def get_by_status(self, status: str):
        schools = []
        async for school in self.collection.find({"status": status}):
            school["_id"] = str(school["_id"])
            schools.append(school)
        return schools
