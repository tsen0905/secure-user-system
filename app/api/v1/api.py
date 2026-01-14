from fastapi import APIRouter
from app.api.v1.routers import auth, users, admin

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["🔑 身分驗證 (Auth)"])
api_router.include_router(users.router, prefix="/users", tags=["👤 使用者管理 (Users)"])
api_router.include_router(admin.router, prefix="/admin", tags=["🛡️ 管理員權限 (Admin)"])
