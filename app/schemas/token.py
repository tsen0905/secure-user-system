from typing import Optional
from pydantic import BaseModel, Field

class Token(BaseModel):
    access_token: str = Field(..., title="存取權杖")
    token_type: str = Field(..., title="權杖類型")

class TokenPayload(BaseModel):
    sub: Optional[str] = None
