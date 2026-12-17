from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)
    document_id: str | None = Field(default=None, description="Optional: restrict search to one uploaded PDF")

class SourceReference(BaseModel):
    filename: str
    page: int | None = None

class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceReference]
