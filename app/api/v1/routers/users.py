from typing import Any
from fastapi import APIRouter, Depends
from app.api import deps
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.services.user_service import user_service

router = APIRouter()

@router.get("/me", response_model=UserResponse, summary="獲取當前使用者資訊", description="返回當前已登入使用者的詳細資料。")
async def read_user_me(
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    獲取個人資料
    """
    return current_user

@router.put("/me", response_model=UserResponse, summary="更新當前使用者資訊", description="更新自己的姓名、Email 或密碼。")
async def update_user_me(
    user_in: UserUpdate,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    修改個人帳號資料
    """
    user = await user_service.update_user(current_user, user_in)
    return user
