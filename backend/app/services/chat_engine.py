import json
from openai import AsyncOpenAI
from app.config import settings
from app.services.embedding import search_index
from app.services.timestamp_extractor import extract_timestamps
import logging

logger = logging.getLogger(__name__)
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def stream_chat_response(file_id: str, question: str, chat_history: list):
    """
    Uses Langchain-like concepts but implements streaming directly with OpenAI for simplicity and control.
    Retrieves chunks via FAISS and yields SSE events.
    """
    # 1. Retrieve context
    source_chunks = await search_index(file_id, question, top_k=5)
    
    context_text = "\n\n".join([chunk.get("text", "") for chunk in source_chunks])
    
    # 2. Build Prompt
    system_prompt = (
        "You are an AI assistant helping a user analyze a document or media file. "
        "Answer the user's question using ONLY the provided context. "
        "If you don't know the answer based on the context, say so.\n\n"
        f"Context:\n{context_text}"
    )
    
    messages = [{"role": "system", "content": system_prompt}]
    
    for msg in chat_history:
        messages.append({"role": "user", "content": msg.get("question", "")})
        messages.append({"role": "assistant", "content": msg.get("answer", "")})
        
    messages.append({"role": "user", "content": question})
    
    # 3. Stream from OpenAI
    response = await client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,
        stream=True
    )
    
    full_answer = ""
    
    async for chunk in response:
        if chunk.choices and chunk.choices[0].delta.content:
            token = chunk.choices[0].delta.content
            full_answer += token
            yield f"data: {json.dumps({'token': token, 'done': False})}\n\n"
            
    # 4. Final Event with Sources and Timestamps
    timestamps = extract_timestamps(source_chunks)
    
    sources = []
    for c in source_chunks:
        sources.append({
            "text": c.get("text", "")[:100] + "...",
            "page": c.get("page"),
            "start": c.get("start"),
            "end": c.get("end")
        })
        
    final_data = {
        "token": "",
        "done": True,
        "timestamps": timestamps,
        "sources": sources,
        "full_answer": full_answer # Include so client knows the complete answer if needed
    }
    
    yield f"data: {json.dumps(final_data)}\n\n"
