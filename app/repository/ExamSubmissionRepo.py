from app.core.database import db
from app.repository.BaseRepo import BaseRepo


class ExamSubmissionRepository(BaseRepo):
    def __init__(self):
        super().__init__(db["exam_submissions"])

    async def find_by_student(self, student_id: str):
        subs = []
        async for doc in self.collection.find({"student_id": student_id}).sort(
            "created_at", -1
        ):
            doc["_id"] = str(doc["_id"])
            subs.append(doc)
        return subs

    async def update(self, submission_id: str, data: dict):
        obj_id = self.to_object_id(submission_id)
        result = await self.collection.update_one({"_id": obj_id}, {"$set": data})
        return result.modified_count > 0
