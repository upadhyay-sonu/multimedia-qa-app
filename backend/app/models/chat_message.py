from pydantic import Field, BaseModel
from datetime import datetime, timezone
from typing import Optional, List
from app.models.base import MongoBaseModel, PyObjectId

class SourceDetail(BaseModel):
    text: str
    page: Optional[int] = None
    start: Optional[float] = None
    end: Optional[float] = None

class TimestampDetail(BaseModel):
    topic: str
    start: float
    end: float

class ChatMessageInDB(MongoBaseModel):
    file_id: PyObjectId
    user_id: PyObjectId
    question: str
    answer: str
    sources: List[SourceDetail] = []
    timestamps: List[TimestampDetail] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
