from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from app.db import get_master_db, verify_password
from app.auth import create_access_token

router = APIRouter()

class LoginPayload(BaseModel):
    email: EmailStr
    password: str

@router.post("/login")
async def admin_login(payload: LoginPayload):
    master_db = await get_master_db()
    org = await master_db.organizations.find_one({"admin.email": payload.email})
    if not org:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    admin = org["admin"]
    if not verify_password(payload.password, admin["password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token({"sub": admin["email"], "org": org["organization_name"]})
    return {"access_token": token, "token_type": "bearer"}
