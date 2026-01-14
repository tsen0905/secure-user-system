import logging
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Union, Any
from jose import jwt
from passlib.context import CryptContext
from app.core.config import settings

logger = logging.getLogger(__name__)

# 建立密碼雜湊上下文，強制使用 bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class PasswordTooLongError(ValueError):
    """自訂異常：防止 bcrypt 500 錯誤"""
    pass

def create_access_token(subject: Union[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def _preprocess_password(password: str) -> str:
    """
    【核心修正】採用 SHA-256 預雜湊：
    1. 將任何長度的密碼轉為 32 bytes 的二進位雜湊。
    2. 轉為 64 位元的十六進位字串。
    3. 64 < 72，此結果傳入 bcrypt 絕對不會報錯。
    """
    if not password:
        return ""
    # 強制使用 SHA-256 並取得 64 字元的 hex string
    pre_hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()
    # 雙重保險：再做一次截斷 (雖然 hex 永遠是 64)
    return pre_hashed[:72]

def hash_password(password: str) -> str:
    """
    雜湊密碼
    """
    processed = _preprocess_password(password)
    try:
        return pwd_context.hash(processed)
    except Exception as e:
        logger.error(f"雜湊過程發生未預期錯誤: {e}")
        # 如果還是失敗，做最後的強制截斷嘗試
        return pwd_context.hash(password[:72])

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    驗證密碼
    """
    processed = _preprocess_password(plain_password)
    try:
        return pwd_context.verify(processed, hashed_password)
    except Exception:
        # 為了與舊資料相容（如果之前有沒處理過的資料存入）
        # 可以嘗試直接驗證原密碼（截斷至 72 byte）
        return pwd_context.verify(plain_password[:72], hashed_password)

def get_password_hash(password: str) -> str:
    return hash_password(password)
