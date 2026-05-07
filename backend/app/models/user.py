from pydantic import EmailStr, Field
from datetime import datetime, timezone
from typing import Optional
from app.models.base import MongoBaseModel

class UserInDB(MongoBaseModel):
    email: EmailStr
    hashed_password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True
