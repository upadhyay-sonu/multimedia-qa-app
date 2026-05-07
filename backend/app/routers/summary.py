from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user
from app.services.summarizer import generate_summary
from app.database import get_db
from bson import ObjectId

router = APIRouter(prefix="/summary", tags=["Summary"])

@router.get("/{file_id}")
async def get_summary(file_id: str, current_user: dict = Depends(get_current_user)):
    db = get_db()
    
    f = await db.file_records.find_one({"_id": ObjectId(file_id), "user_id": current_user["_id"]})
    if not f:
        raise HTTPException(status_code=404, detail="File not found")
        
    if f["status"] != "ready":
        raise HTTPException(status_code=400, detail="File is not ready for summarization")
        
    summary = await generate_summary(file_id)
    return summary
