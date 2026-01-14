import logging
from typing import Optional, List
from fastapi import HTTPException, status
from beanie import PydanticObjectId
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash

logger = logging.getLogger(__name__)

class UserService:
    @staticmethod
    async def create_user(user_in: UserCreate) -> User:
        try:
            # ✅ 確保傳入 hash_password 的只有密碼字串
            pw = user_in.password
            
            # 建立使用者物件，這會自動進入我們在 security.py 寫的 SHA-256 預雜湊與 bcrypt 邏輯
            user = User(
                email=user_in.email,
                hashed_password=get_password_hash(pw),
                full_name=user_in.full_name,
                role=user_in.role or UserRole.USER,
                is_active=user_in.is_active
            )
            await user.create()
            return user
        except ValueError as e:
            # 攔截 Pydantic 驗證或底層拋出的長度異常
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            # 捕捉任何可能的 MongoDB 或其他系統錯誤
            logger.error(f"註冊過程發生錯誤: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"伺服器內部錯誤: {str(e)}"
            )

    @staticmethod
    async def get_by_email(email: str) -> Optional[User]:
        return await User.find_one(User.email == email)

    @staticmethod
    async def get_by_id(user_id: PydanticObjectId) -> Optional[User]:
        return await User.get(user_id)
    
    @staticmethod
    async def get_all_users() -> List[User]:
        return await User.find_all().to_list()

    @staticmethod
    async def update_user(user: User, user_in: UserUpdate) -> User:
        try:
            if user_in.password:
                user.hashed_password = get_password_hash(user_in.password)
            
            if user_in.full_name is not None:
                user.full_name = user_in.full_name
            if user_in.email is not None:
                user.email = user_in.email
            
            await user.save()
            return user
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
    
    @staticmethod
    async def delete_user(user_id: PydanticObjectId) -> None:
        user = await User.get(user_id)
        if user:
            await user.delete()

user_service = UserService()
