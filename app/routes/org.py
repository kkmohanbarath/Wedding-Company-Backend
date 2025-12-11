from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field, EmailStr
from app.db import get_master_db, create_org_collection, hash_password
from app.auth import get_current_admin

router = APIRouter()

class OrgCreate(BaseModel):
    organization_name: str = Field(..., min_length=3)
    email: EmailStr
    password: str = Field(..., min_length=6)

class OrgUpdate(BaseModel):
    organization_name: str = Field(..., min_length=3)
    email: EmailStr
    password: str = Field(..., min_length=6)

class OrgQuery(BaseModel):
    organization_name: str

@router.post("/create")
async def create_org(payload: OrgCreate):
    master_db = await get_master_db()
    existing = await master_db.organizations.find_one({"organization_name": payload.organization_name})
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Organization already exists")

    collection_name = f"org_{payload.organization_name}"
    await create_org_collection(collection_name)

    hashed = hash_password(payload.password)
    admin = {"email": payload.email, "password": hashed}
    org_doc = {
        "organization_name": payload.organization_name,
        "collection_name": collection_name,
        "admin": admin
    }
    res = await master_db.organizations.insert_one(org_doc)
    org_doc["id"] = str(res.inserted_id)
    return {"success": True, "organization": org_doc}

@router.get("/get")
async def get_org(organization_name: str):
    master_db = await get_master_db()
    org = await master_db.organizations.find_one({"organization_name": organization_name})
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
    org["id"] = str(org.get("_id"))
    return {"organization": org}

@router.put("/update")
async def update_org(payload: OrgUpdate, admin=Depends(get_current_admin)):
    master_db = await get_master_db()
    org = await master_db.organizations.find_one({"organization_name": payload.organization_name})
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

    # If organization name is same, just update admin credentials
    hashed = hash_password(payload.password)
    await master_db.organizations.update_one({"organization_name": payload.organization_name}, {"$set": {"admin.email": payload.email, "admin.password": hashed}})
    return {"success": True}

@router.delete("/delete")
async def delete_org(organization_name: str, admin=Depends(get_current_admin)):
    master_db = await get_master_db()
    org = await master_db.organizations.find_one({"organization_name": organization_name})
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

    # Only allow admin of that org to delete
    if admin["email"] != org["admin"]["email"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this organization")

    # Drop collection
    await master_db.client[master_db.name].drop_collection(org["collection_name"])
    await master_db.organizations.delete_one({"organization_name": organization_name})
    return {"success": True}
