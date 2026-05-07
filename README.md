# Multimedia QA Web Application

A production-ready, full-stack AI-powered web application that allows users to upload PDF documents, audio, and video files, then interact with an intelligent chatbot to ask questions, get summaries, and navigate multimedia content via AI-extracted timestamps.

## Project Architecture Diagram

```ascii
+----------------+      HTTP/SSE      +----------------+
|                | <----------------> |                |
|  React (Vite)  |                    | FastAPI (Uvicorn)|
|  Frontend      | --- Uploads -----> | Backend        |
|                |                    |                |
+----------------+                    +----------------+
                                        |    |    |   |
    +-----------------------------------+    |    |   +-------------------+
    |                                        |    |                       |
+-------+                                +-------+                    +-------+
| Mongo | <--- Users, Files, Chat -----> | Redis | <--- Caching, ---> | FAISS | <--- Vector
| DB    |                                |       |      Rate limit    | Index |      Search
+-------+                                +-------+                    +-------+
                                                                          ^
                                                                          | API Calls
                                                                          v
                                                                    +-----------+
                                                                    |  OpenAI   |
                                                                    | (Whisper, |
                                                                    |  GPT-4o,  |
                                                                    | Embeddings|
                                                                    +-----------+
```

## Prerequisites
- Docker and Docker Compose
- Node.js 20+ (for local frontend development)
- Python 3.11+ (for local backend development)
- Valid OpenAI API Key

## Local Setup with Docker Compose

1. **Clone the repository** (if applicable) and navigate to the root directory.
2. **Environment Setup**:
   Copy `.env.example` to `.env` in the root directory and fill in your values, particularly your `OPENAI_API_KEY`.
   ```bash
   cp .env.example .env
   ```
3. **Build and Run**:
   ```bash
   docker-compose up --build
   ```
4. **Access the application**:
   - Frontend: `http://localhost:80`
   - Backend API: `http://localhost:8000/api/v1`
   - API Docs: `http://localhost:8000/docs`
   - Mongo Express UI: `http://localhost:8081`

## Environment Variables

See `.env.example` for all configurable environment variables.
- `MONGODB_URL`: Connection string for MongoDB.
- `REDIS_URL`: Connection string for Redis.
- `OPENAI_API_KEY`: Key for accessing OpenAI models.
- `JWT_SECRET_KEY`: Secret used for signing JWTs.

## API Endpoint Reference

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login and get JWT |
| POST | `/api/v1/files/upload` | Upload media/PDF file |
| GET  | `/api/v1/files/` | List user files |
| GET  | `/api/v1/files/{file_id}/status` | Get file processing status |
| POST | `/api/v1/chat/{file_id}` | Streaming chat (SSE) |
| GET  | `/api/v1/summary/{file_id}` | Get structured summary |

## Testing

Run tests via Docker Compose:
```bash
docker-compose -f docker-compose.test.yml up --build --abort-on-container-exit
```

Coverage reports will be generated in the `backend/` directory.

## Deployment

Continuous deployment is handled by GitHub Actions (`.github/workflows/cd.yml`).
Make sure to configure the required GitHub Secrets for your deployment server.
