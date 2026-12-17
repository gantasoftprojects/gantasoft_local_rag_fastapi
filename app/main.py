from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import APP_NAME, APP_VERSION, ensure_directories
from app.core.logging_config import configure_logging
from app.routers import chat, documents

@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_directories()
    configure_logging()
    yield

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Local PDF question-answering API powered by Ollama, LangChain and ChromaDB.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict before production deployment.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(documents.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")

@app.get("/", tags=["Health"])
def home():
    return {"message": "GantaSoft Local AI Document Assistant is running"}

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "service": APP_NAME}
