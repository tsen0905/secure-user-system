from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from beanie import PydanticObjectId

from app.api import deps
from app.models.user import User
from app.schemas.user import UserResponse
from app.services.user_service import user_service

router = APIRouter()

@router.get("/users", response_model=List[UserResponse], summary="管理員：查詢所有使用者", description="獲取全系統的使用者清單（僅管理員可用）。")
async def read_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.get_current_active_superuser),
) -> Any:
    """
    列出所有帳號清單，支援分頁。
    """
    # Note: Implementing skip/limit in service if needed for large datasets
    users = await user_service.get_all_users()
    return users[skip : skip + limit]

@router.delete("/users/{user_id}", response_model=Any, summary="管理員：刪除使用者", description="從系統中刪除指定的使用者（僅管理員可用）。")
async def delete_user(
    user_id: PydanticObjectId,
    current_user: User = Depends(deps.get_current_active_superuser),
) -> Any:
    """
    刪除指定 ID 的使用者。
    """
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    await user_service.delete_user(user_id)
    return {"message": "User deleted successfully"}
