from app.core.database import db
from app.repository.BaseRepo import BaseRepo


class ExamSubjectRepository(BaseRepo):
    def __init__(self):
        super().__init__(db["exam_subjects"])

    async def find_by_code(self, code: str):
        return await self.collection.find_one({"code": code})

    async def find_by_name(self, name: str):
        return await self.collection.find_one({"name": {"$regex": f"^{name}$", "$options": "i"}})

    async def update(self, subject_id: str, data: dict):
        obj_id = self.to_object_id(subject_id)
        result = await self.collection.update_one({"_id": obj_id}, {"$set": data})
        return result.modified_count > 0
