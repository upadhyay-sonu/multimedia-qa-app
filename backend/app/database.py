from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as redis
from app.config import settings

class Database:
    client: AsyncIOMotorClient = None
    db = None
    redis_client = None

db_instance = Database()

async def connect_to_mongo():
    """Create database connection."""
    db_instance.client = AsyncIOMotorClient(settings.MONGODB_URL)
    db_instance.db = db_instance.client[settings.MONGODB_DB_NAME]
    
    # Create indexes for collections
    await db_instance.db.users.create_index("email", unique=True)
    await db_instance.db.file_records.create_index("user_id")
    await db_instance.db.chat_messages.create_index("file_id")
    await db_instance.db.chat_messages.create_index("user_id")

async def close_mongo_connection():
    """Close database connection."""
    if db_instance.client is not None:
        db_instance.client.close()

async def connect_to_redis():
    """Create Redis connection."""
    db_instance.redis_client = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)

async def close_redis_connection():
    """Close Redis connection."""
    if db_instance.redis_client is not None:
        await db_instance.redis_client.close()

def get_db():
    return db_instance.db

def get_redis():
    return db_instance.redis_client
