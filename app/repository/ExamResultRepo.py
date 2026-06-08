from app.core.database import db
from app.repository.BaseRepo import BaseRepo


class ExamResultRepository(BaseRepo):
    def __init__(self):
        super().__init__(db["exam_results"])

    async def find_by_submission(self, submission_id: str):
        return await self.collection.find_one({"submission_id": submission_id})

    async def find_by_student(self, student_id: str):
        results = []
        async for doc in self.collection.find({"student_id": student_id}).sort(
            "created_at", -1
        ):
            doc["_id"] = str(doc["_id"])
            results.append(doc)
        return results

    async def update(self, result_id: str, data: dict):
        obj_id = self.to_object_id(result_id)
        result = await self.collection.update_one({"_id": obj_id}, {"$set": data})
        return result.modified_count > 0

    async def delete(self, result_id: str):
        obj_id = self.to_object_id(result_id)
        result = await self.collection.delete_one({"_id": obj_id})
        return result.deleted_count > 0
