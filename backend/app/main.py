from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.database import connect_to_mongo, close_mongo_connection, connect_to_redis, close_redis_connection, get_db, get_redis
from app.routers import auth, files, chat, summary

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Connecting to MongoDB...")
    await connect_to_mongo()
    logger.info("Connecting to Redis...")
    await connect_to_redis()
    yield
    # Shutdown
    logger.info("Closing MongoDB connection...")
    await close_mongo_connection()
    logger.info("Closing Redis connection...")
    await close_redis_connection()

app = FastAPI(
    title="Multimedia QA API",
    version="1.0.0",
    description="API for AI-powered PDF, audio, and video QA.",
    lifespan=lifespan
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    errors = exc.errors()
    if errors:
        msg = errors[0].get("msg", "Invalid request")
        loc = ".".join(str(x) for x in errors[0].get("loc", []))
        detail = f"{loc}: {msg}" if loc else msg
    else:
        detail = "Invalid request"
    return JSONResponse(
        status_code=422,
        content={"detail": detail}
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(files.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(summary.router, prefix="/api/v1")

@app.get("/health", tags=["Health"])
async def health_check():
    db = get_db()
    redis_client = get_redis()
    
    db_status = "ok"
    redis_status = "ok"
    
    try:
        await db.command("ping")
    except Exception:
        db_status = "error"
        
    try:
        await redis_client.ping()
    except Exception:
        redis_status = "error"
        
    return {
        "status": "ok",
        "mongodb": db_status,
        "redis": redis_status
    }
