import os
import faiss
import json
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.config import settings
from app.database import get_db
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

embeddings = OpenAIEmbeddings(
    model=settings.EMBEDDING_MODEL,
    openai_api_key=settings.OPENAI_API_KEY
)

async def build_and_save_index(file_id: str, text: str, segments: list = None, pages: list = None):
    """
    Chunks the text, embeds it, builds a FAISS index, and saves it.
    Also saves chunk metadata to MongoDB to match indices to sources.
    """
    logger.info(f"Building FAISS index for {file_id}")
    
    # Text splitter: 500 tokens, 50 overlap
    # We use character splitter here as approximation or a TokenTextSplitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=2000, # Approx 500 tokens
        chunk_overlap=200,
        length_function=len,
    )
    
    chunks = text_splitter.split_text(text)
    
    # Generate embeddings
    vectors = await embeddings.aembed_documents(chunks)
    
    # Initialize FAISS index
    dimension = len(vectors[0])
    index = faiss.IndexFlatL2(dimension)
    index.add(faiss.np.array(vectors, dtype=faiss.np.float32))
    
    # Save index to disk
    os.makedirs(settings.FAISS_INDEX_PATH, exist_ok=True)
    index_path = os.path.join(settings.FAISS_INDEX_PATH, f"{file_id}.faiss")
    faiss.write_index(index, index_path)
    
    # Build metadata mapping for each chunk
    chunk_metadata = []
    for i, chunk in enumerate(chunks):
        meta = {
            "file_id": ObjectId(file_id),
            "chunk_index": i,
            "text": chunk,
            "page": None,
            "start": None,
            "end": None
        }
        
        # Try to map to original page/segment for source attribution
        # This is a naive substring matching for mapping
        if pages:
            for p in pages:
                if chunk[:100] in p['text']:
                    meta["page"] = p['page']
                    break
        elif segments:
            for seg in segments:
                if chunk[:50] in seg['text']:
                    meta["start"] = seg['start']
                    meta["end"] = seg['end']
                    break
                    
        chunk_metadata.append(meta)
        
    db = get_db()
    if chunk_metadata:
        await db.chunks.insert_many(chunk_metadata)
        
    return index_path

async def search_index(file_id: str, query: str, top_k: int = 5) -> list:
    """
    Searches the FAISS index for the given query and returns relevant chunks.
    """
    index_path = os.path.join(settings.FAISS_INDEX_PATH, f"{file_id}.faiss")
    if not os.path.exists(index_path):
        return []
        
    index = faiss.read_index(index_path)
    query_vector = await embeddings.aembed_query(query)
    
    distances, indices = index.search(faiss.np.array([query_vector], dtype=faiss.np.float32), top_k)
    
    db = get_db()
    results = []
    
    for idx in indices[0]:
        if idx != -1:
            chunk = await db.chunks.find_one({"file_id": ObjectId(file_id), "chunk_index": int(idx)})
            if chunk:
                results.append(chunk)
                
    return results
