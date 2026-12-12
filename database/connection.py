import os
from typing import Optional
from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase
from dotenv import load_dotenv


load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME")


class Database:
    client: Optional[AsyncMongoClient] = None
    db: Optional[AsyncDatabase] = None


db_instance = Database()


async def connect_to_mongo():
    try:
        db_instance.client = AsyncMongoClient(MONGODB_URI)
        db_instance.db = db_instance.client[DATABASE_NAME]

        await db_instance.client.admin.command("ping")

        print("Connected to MongoDB")

    except Exception:
        if db_instance.client:
            await db_instance.client.close()

        db_instance.client = None
        db_instance.db = None

        raise
    



async def close_mongo_connection():
    if db_instance.client:
        await db_instance.client.close()

        db_instance.client = None
        db_instance.db = None

        print("Closed MongoDB connection")


def get_db() -> AsyncDatabase:
    if db_instance.db is None:
        raise RuntimeError("Database is not initialized.")

    return db_instance.db

def test_connection():
    try:
        client.admin.command("ping")
        print("MongoDB connected successfully!")
    except Exception as e:
        print("Connection failed:", e)