from pydantic import BaseModel
from typing import List, Optional

class ChatRequest(BaseModel):
    question: str
    chat_history: List[dict] = []

class SourceDetailResponse(BaseModel):
    text: str
    page: Optional[int] = None
    start: Optional[float] = None
    end: Optional[float] = None

class TimestampDetailResponse(BaseModel):
    topic: str
    start: float
    end: float

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceDetailResponse] = []
    timestamps: List[TimestampDetailResponse] = []
