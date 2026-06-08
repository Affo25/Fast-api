from bson import ObjectId

class BaseRepo:
    def __init__(self, collection):
        self.collection = collection

    def to_object_id(self, id_str):
        try:
            return ObjectId(id_str)
        except Exception as e:
            raise ValueError(f"Invalid ID format: {id_str}")

    async def create(self, data):
        result = await self.collection.insert_one(data)
        return str(result.inserted_id)
    
    async def find_by_id(self, id_str):
        obj_id = self.to_object_id(id_str)
        return await self.collection.find_one({"_id": obj_id})
    
    async def get_all(self):
        users = []
        async for user in self.collection.find():
            user["_id"] = str(user["_id"])
            users.append(user)
        return users
    
    async def update(self, id_str, data: dict):
        obj_id = self.to_object_id(id_str)
        result = await self.collection.update_one({"_id": obj_id}, {"$set": data})
        return result.matched_count > 0

    async def deleteUser(self, id_str):
        obj_id = self.to_object_id(id_str)
        result = await self.collection.delete_one({"_id": obj_id})
        return result.deleted_count > 0