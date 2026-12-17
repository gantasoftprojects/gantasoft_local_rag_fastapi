from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from app.core.config import CHROMA_DIR, EMBEDDING_MODEL, OLLAMA_BASE_URL

COLLECTION_NAME = "gantasoft_pdf_knowledge"

def get_embeddings():
    return OllamaEmbeddings(model=EMBEDDING_MODEL, base_url=OLLAMA_BASE_URL)

def get_vector_store():
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR),
    )
