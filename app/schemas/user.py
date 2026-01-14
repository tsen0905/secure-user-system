from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.models.user import UserRole

# 基礎使用者屬性
class UserBase(BaseModel):
    email: Optional[EmailStr] = Field(None, title="電子郵件")
    is_active: Optional[bool] = Field(True, title="是否啟用")
    full_name: Optional[str] = Field(None, title="全名")
    role: Optional[UserRole] = Field(UserRole.USER, title="角色")

# 註冊新使用者時所需資料
class UserCreate(UserBase):
    email: EmailStr = Field(..., title="電子郵件")
    password: str = Field(..., title="密碼")

    @field_validator("password")
    @classmethod
    def password_validation(cls, v: str) -> str:
        # ✅ Pydantic 驗證：擋掉超過 72 bytes 的原始輸入。這會回傳 422 錯誤。
        if len(v.encode("utf-8")) > 72:
            raise ValueError("密碼太長：bcrypt 接受之最大長度為 72 bytes")
        if len(v) < 8:
            raise ValueError("密碼太短：最少需為 8 個字元")
        return v

# 回傳給客戶端的資料格式
class UserResponse(UserBase):
    id: str = Field(..., title="使用者 ID")

    class Config:
        from_attributes = True
        populate_by_name = True

# 更新使用者資料格式
class UserUpdate(BaseModel):
    password: Optional[str] = Field(None, title="新密碼")
    full_name: Optional[str] = Field(None, title="新全名")
    email: Optional[EmailStr] = Field(None, title="新電子郵件")

    @field_validator("password")
    @classmethod
    def password_validation(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if len(v.encode("utf-8")) > 72:
            raise ValueError("密碼太長：bcrypt 接受之最大長度為 72 bytes")
        if len(v) < 8:
            raise ValueError("密碼太短：最少需為 8 個字元")
        return v
