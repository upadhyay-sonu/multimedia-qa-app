from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from app.schemas.file import FileResponse, FileStatusResponse
from app.models.file_record import FileRecordInDB
from app.dependencies import get_current_user
from app.utils.file_handler import save_upload_file, delete_file
from app.config import settings
from app.database import get_db
from bson import ObjectId
import os

from app.services.pdf_parser import parse_pdf
from app.services.transcription import transcribe_media
from app.services.embedding import build_and_save_index

router = APIRouter(prefix="/files", tags=["Files"])

async def process_file_background(file_id: str, file_path: str, file_type: str):
    db = get_db()
    try:
        await db.file_records.update_one({"_id": ObjectId(file_id)}, {"$set": {"status": "processing"}})
        
        full_text = ""
        segments = []
        pages = []
        
        if file_type == "pdf":
            result = parse_pdf(file_path)
            full_text = result["full_text"]
            pages = result["pages"]
            await db.file_records.update_one(
                {"_id": ObjectId(file_id)},
                {"$set": {"pages": pages, "full_text": full_text}}
            )
        elif file_type in ["audio", "video"]:
            result = await transcribe_media(file_path, file_type)
            full_text = result["full_text"]
            segments = result["segments"]
            await db.file_records.update_one(
                {"_id": ObjectId(file_id)},
                {"$set": {"transcript_segments": segments, "full_text": full_text}}
            )
            
        # Build embeddings
        index_path = await build_and_save_index(file_id, full_text, segments, pages)
        
        await db.file_records.update_one(
            {"_id": ObjectId(file_id)},
            {"$set": {"status": "ready", "faiss_index_path": index_path}}
        )
        
    except Exception as e:
        await db.file_records.update_one(
            {"_id": ObjectId(file_id)},
            {"$set": {"status": "error", "error_message": str(e)}}
        )

@router.post("/upload", response_model=FileResponse)
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in settings.ALLOWED_FILE_TYPES:
        raise HTTPException(status_code=400, detail="File type not allowed")
        
    file_type = "pdf" if ext == ".pdf" else ("audio" if ext in [".mp3", ".wav", ".m4a"] else "video")
    
    db = get_db()
    
    # Create preliminary record
    file_record = FileRecordInDB(
        user_id=current_user["_id"],
        original_filename=file.filename,
        file_type=file_type,
        file_path="",
        file_size_bytes=0 # Size isn't easily obtained synchronously without reading
    )
    
    result = await db.file_records.insert_one(file_record.model_dump(by_alias=True, exclude={"id"}))
    file_id = str(result.inserted_id)
    
    # Save file
    file_path = await save_upload_file(file, current_user["_id"], file_id)
    file_size = os.path.getsize(file_path)
    
    # Update path and size
    await db.file_records.update_one(
        {"_id": ObjectId(file_id)},
        {"$set": {"file_path": file_path, "file_size_bytes": file_size}}
    )
    
    # Trigger background processing
    background_tasks.add_task(process_file_background, file_id, file_path, file_type)
    
    return FileResponse(
        id=file_id,
        user_id=current_user["_id"],
        original_filename=file.filename,
        file_type=file_type,
        file_size_bytes=file_size,
        status="pending",
        created_at=file_record.created_at
    )

@router.get("/", response_model=list[FileResponse])
async def list_files(current_user: dict = Depends(get_current_user)):
    db = get_db()
    cursor = db.file_records.find({"user_id": current_user["_id"]})
    files = await cursor.to_list(length=100)
    
    return [
        FileResponse(
            id=str(f["_id"]),
            user_id=f["user_id"],
            original_filename=f["original_filename"],
            file_type=f["file_type"],
            file_size_bytes=f["file_size_bytes"],
            status=f["status"],
            error_message=f.get("error_message"),
            created_at=f["created_at"],
            processed_at=f.get("processed_at")
        ) for f in files
    ]

@router.get("/{file_id}/status", response_model=FileStatusResponse)
async def get_file_status(file_id: str, current_user: dict = Depends(get_current_user)):
    db = get_db()
    f = await db.file_records.find_one({"_id": ObjectId(file_id), "user_id": current_user["_id"]})
    if not f:
        raise HTTPException(status_code=404, detail="File not found")
    return FileStatusResponse(status=f["status"], error_message=f.get("error_message"))

@router.delete("/{file_id}")
async def delete_file_endpoint(file_id: str, current_user: dict = Depends(get_current_user)):
    db = get_db()
    f = await db.file_records.find_one({"_id": ObjectId(file_id), "user_id": current_user["_id"]})
    if not f:
        raise HTTPException(status_code=404, detail="File not found")
        
    delete_file(f["file_path"])
    
    # Delete FAISS index
    if f.get("faiss_index_path") and os.path.exists(f["faiss_index_path"]):
        os.remove(f["faiss_index_path"])
        
    await db.file_records.delete_one({"_id": ObjectId(file_id)})
    await db.chunks.delete_many({"file_id": ObjectId(file_id)})
    
    return {"status": "deleted"}
