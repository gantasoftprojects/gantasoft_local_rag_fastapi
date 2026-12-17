import logging
from pathlib import Path
from uuid import uuid4
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.config import CHUNK_OVERLAP, CHUNK_SIZE
from app.services.vector_store import get_vector_store

logger = logging.getLogger(__name__)

def process_pdf(pdf_path: Path, document_id: str, original_filename: str):
    if not pdf_path.exists():
        raise FileNotFoundError("Uploaded PDF file was not found.")
    pages = PyPDFLoader(str(pdf_path)).load()
    if not pages:
        raise ValueError("No readable text was found in this PDF.")
    for page in pages:
        page.metadata["document_id"] = document_id
        page.metadata["source"] = original_filename
        # PyPDFLoader page metadata is zero-based.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""],
    )
    chunks = splitter.split_documents(pages)
    if not chunks:
        raise ValueError("The PDF did not contain extractable text.")
    store = get_vector_store()
    store.delete(where={"document_id": document_id})
    store.add_documents(documents=chunks, ids=[str(uuid4()) for _ in chunks])
    logger.info("Processed document_id=%s pages=%s chunks=%s", document_id, len(pages), len(chunks))
    return len(pages), len(chunks)
