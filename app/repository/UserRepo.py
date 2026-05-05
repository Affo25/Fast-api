
from app.repository.BaseRepo import BaseRepo
from app.core.database import db
class UserRepository(BaseRepo):
    def __init__(self):
        super().__init__(db["users"])

    async def find_by_email(self, email):
        return await self.collection.find_one({"email": email})