from pydantic import BaseModel

class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    message: str

class DocumentProcessResponse(BaseModel):
    document_id: str
    filename: str
    pages_processed: int
    chunks_created: int
    message: str

class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    status: str
