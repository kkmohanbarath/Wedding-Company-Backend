from fastapi import FastAPI
from app.routes import org, admin

app = FastAPI(title="Organization Management Service")

app.include_router(org.router, prefix="/org", tags=["org"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])
