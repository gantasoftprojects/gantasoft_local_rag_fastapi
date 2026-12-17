import json
import threading
from app.core.config import MANIFEST_FILE, ensure_directories

_lock = threading.Lock()

def _read() -> dict:
    ensure_directories()
    try:
        return json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}

def _write(data: dict) -> None:
    MANIFEST_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

def add_document(document_id: str, filename: str, stored_name: str, status: str = "uploaded"):
    with _lock:
        data = _read()
        data[document_id] = {
            "document_id": document_id, "filename": filename,
            "stored_name": stored_name, "status": status,
        }
        _write(data)

def update_status(document_id: str, status: str):
    with _lock:
        data = _read()
        if document_id in data:
            data[document_id]["status"] = status
            _write(data)

def get_document(document_id: str):
    return _read().get(document_id)

def list_documents():
    return [
        {"document_id": item["document_id"], "filename": item["filename"], "status": item["status"]}
        for item in _read().values()
    ]

def remove_document(document_id: str):
    with _lock:
        data = _read()
        item = data.pop(document_id, None)
        _write(data)
        return item
