import logging
from langchain_ollama import ChatOllama
from app.core.config import CHAT_MODEL, OLLAMA_BASE_URL, RETRIEVER_K
from app.services.vector_store import get_vector_store

logger = logging.getLogger(__name__)

SYSTEM_INSTRUCTIONS = (
    "You are a helpful document question-answering assistant. "
    "Answer using only the supplied context. If the context does not contain "
    "the answer, say: I couldn't find that information in the uploaded document. "
    "Do not invent facts. Keep the answer clear and easy to understand."
)

def ask_question(question: str, document_id: str | None = None):
    store = get_vector_store()
    search_filter = {"document_id": document_id} if document_id else None
    results = store.similarity_search(question, k=RETRIEVER_K, filter=search_filter)
    if not results:
        return (
            "I couldn't find relevant information in the processed documents. "
            "Please upload and process a PDF, then try again.",
            [],
        )
    context_parts, sources, seen = [], [], set()
    for doc in results:
        filename = doc.metadata.get("source", "Unknown file")
        page_index = doc.metadata.get("page")
        page_number = page_index + 1 if isinstance(page_index, int) else None
        context_parts.append(
            f"[Source: {filename}, page: {page_number or 'unknown'}]\n{doc.page_content}"
        )
        source_key = (filename, page_number)
        if source_key not in seen:
            sources.append({"filename": filename, "page": page_number})
            seen.add(source_key)
    context = "\n\n---\n\n".join(context_parts)
    prompt = f'''{SYSTEM_INSTRUCTIONS}

Context:
{context}

Question:
{question}

Answer:'''
    llm = ChatOllama(model=CHAT_MODEL, base_url=OLLAMA_BASE_URL, temperature=0)
    response = llm.invoke(prompt)
    answer = response.content if hasattr(response, "content") else str(response)
    logger.info("Answered question using %s retrieved chunks", len(results))
    return answer, sources
