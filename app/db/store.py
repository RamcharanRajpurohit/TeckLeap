from contextlib import asynccontextmanager
from fastapi import FastAPI
import os

from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("DB_NAME", "devplaza")

# In-memory fallback store
_inmemory_db: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    if MONGODB_URI:
        from motor.motor_asyncio import AsyncIOMotorClient
        app.mongodb_client = AsyncIOMotorClient(MONGODB_URI)
        app.db = app.mongodb_client[DB_NAME]
        app.candidates = app.db["candidates"]
        await app.candidates.create_index("email", unique=True)
        app.use_mongo = True
        print("Connected to MongoDB")
    else:
        app.mongodb_client = None
        app.candidates = None
        app.use_mongo = False
        print("MONGODB_URI not set — using in-memory store")
    yield
    if app.mongodb_client:
        app.mongodb_client.close()


def get_inmemory_db() -> dict:
    return _inmemory_db
