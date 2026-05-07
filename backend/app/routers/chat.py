from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from app.schemas.chat import ChatRequest
from app.dependencies import get_current_user
from app.services.chat_engine import stream_chat_response
from app.database import get_db
from bson import ObjectId

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/{file_id}")
async def chat_endpoint(file_id: str, request: ChatRequest, current_user: dict = Depends(get_current_user)):
    db = get_db()
    
    # Ensure file exists and belongs to user
    f = await db.file_records.find_one({"_id": ObjectId(file_id), "user_id": current_user["_id"]})
    if not f:
        raise HTTPException(status_code=404, detail="File not found")
        
    if f["status"] != "ready":
        raise HTTPException(status_code=400, detail="File is not ready for chat yet")
        
    return StreamingResponse(
        stream_chat_response(file_id, request.question, request.chat_history),
        media_type="text/event-stream"
    )
