from pydantic import Field, BaseModel
from datetime import datetime, timezone
from typing import Optional, List, Literal
from app.models.base import MongoBaseModel, PyObjectId

class TranscriptSegment(BaseModel):
    text: str
    start: float
    end: float

class Page(BaseModel):
    page: int
    text: str

class FileRecordInDB(MongoBaseModel):
    user_id: PyObjectId
    original_filename: str
    file_type: Literal["pdf", "audio", "video"]
    file_path: str
    file_size_bytes: int
    status: Literal["pending", "processing", "ready", "error"] = "pending"
    error_message: Optional[str] = None
    transcript_segments: List[TranscriptSegment] = []
    pages: List[Page] = []
    full_text: str = ""
    faiss_index_path: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    processed_at: Optional[datetime] = None
