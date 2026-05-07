import os
from openai import AsyncOpenAI
import moviepy.editor as mp
from app.config import settings
import logging

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def transcribe_media(file_path: str, file_type: str) -> dict:
    """
    Transcribes audio or video using OpenAI's Whisper API.
    For video files, it extracts the audio first.
    """
    logger.info(f"Transcribing media: {file_path}")
    
    audio_path = file_path
    
    # If video, extract audio using moviepy
    if file_type == "video":
        logger.info("Extracting audio from video...")
        audio_path = file_path.rsplit(".", 1)[0] + "_extracted.mp3"
        try:
            video = mp.VideoFileClip(file_path)
            video.audio.write_audiofile(audio_path, logger=None)
            video.close()
        except Exception as e:
            logger.error(f"Failed to extract audio: {str(e)}")
            raise e

    try:
        with open(audio_path, "rb") as audio_file:
            response = await client.audio.transcriptions.create(
                model=settings.WHISPER_MODEL,
                file=audio_file,
                response_format="verbose_json",
                timestamp_granularities=["segment"]
            )
            
        full_text = response.text
        segments = []
        
        if hasattr(response, 'segments'):
            for seg in response.segments:
                segments.append({
                    "text": seg['text'].strip(),
                    "start": seg['start'],
                    "end": seg['end']
                })
        
        # Cleanup extracted audio
        if file_type == "video" and os.path.exists(audio_path):
            os.remove(audio_path)
            
        return {
            "full_text": full_text,
            "segments": segments
        }
    except Exception as e:
        logger.error(f"Error transcribing media: {str(e)}")
        if file_type == "video" and os.path.exists(audio_path):
            os.remove(audio_path)
        raise e
