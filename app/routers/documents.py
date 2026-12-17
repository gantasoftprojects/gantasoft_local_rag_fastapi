import logging
from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, File, HTTPException, UploadFile, status
from app.core.config import MAX_UPLOAD_BYTES, UPLOAD_DIR
from app.schemas.document_schema import DocumentInfo, DocumentProcessResponse, DocumentUploadResponse
from app.services.document_service import process_pdf
from app.services.manifest_service import add_document, get_document, list_documents, remove_document, update_status
from app.services.vector_store import get_vector_store

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_pdf(file: UploadFile = File(...)):
    original_name = Path(file.filename or "document.pdf").name
    if not original_name.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="PDF exceeds the 20 MB upload limit.")
    if not content.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")
    document_id = str(uuid4())
    stored_name = f"{document_id}.pdf"
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIR / stored_name).write_bytes(content)
    add_document(document_id, original_name, stored_name)
    logger.info("Uploaded filename=%s document_id=%s", original_name, document_id)
    return DocumentUploadResponse(
        document_id=document_id, filename=original_name,
        message="PDF uploaded successfully. Call the process endpoint next.",
    )

@router.post("/{document_id}/process", response_model=DocumentProcessResponse)
def process_uploaded_pdf(document_id: str):
    item = get_document(document_id)
    if not item:
        raise HTTPException(status_code=404, detail="Document ID was not found.")
    pdf_path = UPLOAD_DIR / item["stored_name"]
    try:
        update_status(document_id, "processing")
        pages, chunks = process_pdf(pdf_path, document_id, item["filename"])
        update_status(document_id, "processed")
        return DocumentProcessResponse(
            document_id=document_id, filename=item["filename"],
            pages_processed=pages, chunks_created=chunks,
            message="PDF processed and indexed successfully.",
        )
    except FileNotFoundError as exc:
        update_status(document_id, "failed")
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        update_status(document_id, "failed")
        logger.exception("PDF processing failed for document_id=%s", document_id)
        raise HTTPException(
            status_code=500,
            detail="PDF processing failed. Check that Ollama and the embedding model are running.",
        ) from exc

@router.get("/", response_model=list[DocumentInfo])
def get_documents():
    return list_documents()

@router.delete("/{document_id}")
def delete_document(document_id: str):
    item = get_document(document_id)
    if not item:
        raise HTTPException(status_code=404, detail="Document ID was not found.")
    try:
        get_vector_store().delete(where={"document_id": document_id})
    except Exception:
        logger.exception("Could not delete vector records for %s", document_id)
    file_path = UPLOAD_DIR / item["stored_name"]
    if file_path.exists():
        file_path.unlink()
    remove_document(document_id)
    return {"message": "Document and its indexed chunks were deleted.", "document_id": document_id}
