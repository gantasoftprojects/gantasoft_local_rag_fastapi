import logging
from fastapi import APIRouter, HTTPException
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services.manifest_service import get_document
from app.services.rag_service import ask_question

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/ask", response_model=ChatResponse)
def chat_with_documents(request: ChatRequest):
    if request.document_id:
        item = get_document(request.document_id)
        if not item:
            raise HTTPException(status_code=404, detail="Document ID was not found.")
        if item["status"] != "processed":
            raise HTTPException(status_code=409, detail="This PDF has not been processed yet.")
    try:
        answer, sources = ask_question(request.question, request.document_id)
        return ChatResponse(question=request.question, answer=answer, sources=sources)
    except Exception as exc:
        logger.exception("Question answering failed")
        raise HTTPException(
            status_code=503,
            detail="Could not generate an answer. Check Ollama and ensure the required models are available.",
        ) from exc
