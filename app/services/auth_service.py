from typing import Optional
from app.models.user import User
from app.core.security import verify_password
from app.services.user_service import user_service

class AuthService:
    @staticmethod
    async def authenticate_user(email: str, password: str) -> Optional[User]:
        user = await user_service.get_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

auth_service = AuthService()
