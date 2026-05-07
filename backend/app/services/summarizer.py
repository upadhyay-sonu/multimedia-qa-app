import json
from openai import AsyncOpenAI
from app.config import settings
from app.database import get_redis
from app.database import get_db
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def generate_summary(file_id: str) -> dict:
    """
    Generates a structured summary using GPT-4o.
    Uses Redis caching to avoid regenerating.
    """
    redis = get_redis()
    cache_key = f"summary:{file_id}"
    
    # Check cache
    cached = await redis.get(cache_key)
    if cached:
        logger.info(f"Summary cache hit for {file_id}")
        return json.loads(cached)
        
    logger.info(f"Generating summary for {file_id}")
    
    db = get_db()
    file_record = await db.file_records.find_one({"_id": ObjectId(file_id)})
    if not file_record:
        raise ValueError("File not found")
        
    full_text = file_record.get("full_text", "")
    # Truncate to avoid exceeding context limits naively
    if len(full_text) > 40000:
        full_text = full_text[:40000]
        
    prompt = f"""
    Please analyze the following text and provide a structured summary in JSON format.
    The text is from a {file_record.get('file_type', 'document')}.
    
    Return exactly this JSON structure:
    {{
        "executive_summary": "A high-level overview of the entire content (1-2 paragraphs)",
        "key_topics": ["Topic 1", "Topic 2", "Topic 3"],
        "important_details": ["Detail 1", "Detail 2"],
        "chapter_breakdown": [
            {{"title": "Section/Chapter 1", "description": "Brief description"}}
        ]
    }}
    
    Text to summarize:
    {full_text}
    """
    
    response = await client.chat.completions.create(
        model=settings.LLM_MODEL,
        response_format={ "type": "json_object" },
        messages=[
            {"role": "system", "content": "You are a precise, structured summarization AI."},
            {"role": "user", "content": prompt}
        ]
    )
    
    summary_text = response.choices[0].message.content
    try:
        summary_json = json.loads(summary_text)
        # Cache for 24 hours
        await redis.setex(cache_key, 86400, json.dumps(summary_json))
        return summary_json
    except Exception as e:
        logger.error(f"Failed to parse summary JSON: {e}")
        raise ValueError("Failed to generate structured summary")
