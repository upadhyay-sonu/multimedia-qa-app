import os
import aiofiles
from app.config import settings

async def save_upload_file(upload_file, user_id: str, file_id: str) -> str:
    """
    Saves an uploaded file to the local disk.
    Returns the absolute path to the saved file.
    """
    user_dir = os.path.join(settings.UPLOAD_DIR, str(user_id), str(file_id))
    os.makedirs(user_dir, exist_ok=True)
    
    file_path = os.path.join(user_dir, upload_file.filename)
    
    async with aiofiles.open(file_path, 'wb') as out_file:
        content = await upload_file.read()
        await out_file.write(content)
        
    return file_path

def delete_file(file_path: str):
    """Deletes a file from the local disk."""
    if os.path.exists(file_path):
        os.remove(file_path)
