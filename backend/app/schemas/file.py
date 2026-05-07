from pydantic import BaseModel
from typing import Optional, List, Literal
from datetime import datetime

class FileResponse(BaseModel):
    id: str
    user_id: str
    original_filename: str
    file_type: str
    file_size_bytes: int
    status: str
    error_message: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None

class FileStatusResponse(BaseModel):
    status: str
    error_message: Optional[str] = None
