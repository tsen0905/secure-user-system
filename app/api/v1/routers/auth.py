from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from app.core.ratelimit import limiter

from app.core import security
from app.core.config import settings
from app.services.auth_service import auth_service
from app.services.user_service import user_service
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserResponse

router = APIRouter()

@router.post("/login", response_model=Token, summary="使用者登入", description="輸入帳號密碼以換取 JWT 存取權杖。")
@limiter.limit("5/minute")
async def login_access_token(request: Request, form_data: OAuth2PasswordRequestForm = Depends()) -> Any:
    """
    OAuth2 標準登入介面，成功後會回傳 access_token
    """
    user = await auth_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    elif not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": security.create_access_token(
            user.id, expires_delta=access_token_expires
        ),
        "token_type": "bearer",
    }

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="註冊新帳號", description="建立新的使用者帳號。")
async def register_user(user_in: UserCreate) -> Any:
    """
    輸入基本資料進行註冊，預設角色為 user
    """
    user = await user_service.get_by_email(user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this user name already exists in the system",
        )
    user = await user_service.create_user(user_in)
    return user
