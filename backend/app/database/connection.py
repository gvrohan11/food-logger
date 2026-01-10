import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.server_api import ServerApi

MONGODB_URL = os.getenv("MONGODB_URL")

client = AsyncIOMotorClient(MONGODB_URL, server_api=ServerApi("1"))
db = client.nutrition_logger

# Collections
users_collection = db.users
food_logs_collection = db.food_logs
# nutrition_cache_collection = db.nutrition_cache


async def ping_db():
    """Test MongoDB connection"""
    try:
        await client.admin.command('ping')
        print("✅ MongoDB connected!")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")