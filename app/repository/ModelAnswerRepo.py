from app.core.database import db
from app.repository.BaseRepo import BaseRepo


class ModelAnswerRepository(BaseRepo):
    def __init__(self):
        super().__init__(db["model_answers"])

    async def find_by_subject(self, subject_id: str):
        answers = []
        async for doc in self.collection.find({"subject_id": subject_id}):
            doc["_id"] = str(doc["_id"])
            answers.append(doc)
        return answers

    async def update(self, answer_id: str, data: dict):
        obj_id = self.to_object_id(answer_id)
        result = await self.collection.update_one({"_id": obj_id}, {"$set": data})
        return result.modified_count > 0

    async def delete(self, answer_id: str):
        obj_id = self.to_object_id(answer_id)
        result = await self.collection.delete_one({"_id": obj_id})
        return result.deleted_count > 0
