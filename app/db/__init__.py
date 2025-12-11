from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import MONGO_URI, MASTER_DB
from passlib.context import CryptContext
import asyncio

_client = AsyncIOMotorClient(MONGO_URI)

async def get_master_db():
    # Return the master database object
    return _client[MASTER_DB]

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

async def create_org_collection(name: str):
    db = _client[MASTER_DB]
    # create a collection in the master DB; for simplicity we keep collections under the same DB
    # In a full multi-tenant system you might create separate DBs per tenant
    await db.create_collection(name)
    return True
