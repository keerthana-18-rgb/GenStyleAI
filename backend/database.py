import motor.motor_asyncio
import os
from dotenv import load_dotenv
import asyncio

load_dotenv()

MONGO_DETAILS = os.getenv("MONGO_URL", "mongodb://localhost:27017")

# Global mock storage for hackathon stability if MongoDB is missing
_MOCK_HISTORY = []

try:
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_DETAILS, serverSelectionTimeoutMS=2000)
    database = client.genstyle_db
    user_collection = database.get_collection("users")
    history_collection = database.get_collection("style_history")
    # Quick check for connection
    client.server_info()
    USE_MOCK = False
    # print("✅ Connected to MongoDB")
except Exception as e:
    # print(f"⚠️ MongoDB not found, using In-Memory Mock Database: {e}")
    USE_MOCK = True

async def add_history(history_data: dict) -> dict:
    if USE_MOCK:
        history_data["_id"] = f"mock_{len(_MOCK_HISTORY)}"
        _MOCK_HISTORY.append(history_data)
        return history_data
    
    history = await history_collection.insert_one(history_data)
    new_history = await history_collection.find_one({"_id": history.inserted_id})
    return new_history

async def get_user_history(user_id: str):
    if USE_MOCK:
        return [item for item in _MOCK_HISTORY if item.get("user_id") == user_id]
        
    history = []
    async for item in history_collection.find({"user_id": user_id}):
        item["_id"] = str(item["_id"])
        history.append(item)
    return history
