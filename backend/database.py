from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import Depends
from typing import AsyncGenerator
import os

async def get_database():
    # This would be set up in main.py startup event
    from main import app
    return app.mongodb

async def get_db_client() -> AsyncGenerator[AsyncIOMotorClient, None]:
    # This would be set up in main.py startup event
    from main import app
    yield app.mongodb_client
