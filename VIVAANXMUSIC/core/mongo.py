
from motor.motor_asyncio import AsyncIOMotorClient

from config import MONGO_DB_URI
from ..logging import LOGGER

LOGGER(__name__).info("Connecting to your Mongo Database...")

try:
    _mongo_async_ = AsyncIOMotorClient(
        MONGO_DB_URI,
        w="majority",
        serverSelectionTimeoutMS=10000,
        connectTimeoutMS=10000,
    )

    mongodb = _mongo_async_.TGN

    LOGGER(__name__).info("Connected to your Mongo Database.")

except Exception as e:
    LOGGER(__name__).error(
        f"Failed to connect to Mongo Database: {e}"
    )
    raise
    
