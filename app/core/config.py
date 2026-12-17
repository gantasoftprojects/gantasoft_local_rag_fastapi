from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
CHROMA_DIR = DATA_DIR / "chroma"
LOG_DIR = BASE_DIR / "logs"
MANIFEST_FILE = DATA_DIR / "documents.json"

APP_NAME = "GantaSoft Local AI Document Assistant"
APP_VERSION = "1.0.0"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")
EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "120"))
RETRIEVER_K = int(os.getenv("RETRIEVER_K", "4"))
MAX_UPLOAD_BYTES = 20 * 1024 * 1024

def ensure_directories():
    for folder in (DATA_DIR, UPLOAD_DIR, CHROMA_DIR, LOG_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    if not MANIFEST_FILE.exists():
        MANIFEST_FILE.write_text("{}", encoding="utf-8")
