# Document API: create/save, list, load (async).
from pathlib import Path
from fastapi import APIRouter, HTTPException
from backend.model_handler import (
    create_document,
    get_document_by_id,
    get_documents_list,
    update_document,
)
from backend.schemas import DocumentCreate, DocumentListItem, DocumentResponse, DocumentSaveResponse
import aiofiles
import json

BASE_DIR = Path(__file__).resolve().parent.parent
STORAGE = BASE_DIR / "storage" / "documents"

router = APIRouter()


def _content_path(doc_id: int) -> Path:
    return STORAGE / f"doc_{doc_id}.json"


# List all documents (metadata only).
@router.get("", response_model=list[DocumentListItem])
async def list_documents():
    rows = await get_documents_list()
    return [
        DocumentListItem(
            id=r.id,
            title=r.title,
            template_ref=r.template_ref,
            created_at=r.created_at.isoformat() if r.created_at else None,
            updated_at=r.updated_at.isoformat() if r.updated_at else None,
        )
        for r in rows
    ]


# Load a document by id (metadata + content).
@router.get("/{doc_id}", response_model=DocumentResponse)
async def get_document(doc_id: int):
    doc = await get_document_by_id(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    path = _content_path(doc_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Document content file missing")
    async with aiofiles.open(path, "r") as f:
        content = json.loads(await f.read())

    return DocumentResponse(
        id=doc.id,
        title=doc.title,
        template_ref=doc.template_ref,
        created_at=doc.created_at.isoformat() if doc.created_at else "",
        updated_at=doc.updated_at.isoformat() if doc.updated_at else "",
        content=content,
    )


# Create a new document or save (update) an existing one.
@router.post("", status_code=201, response_model=DocumentSaveResponse)
async def create_or_save_document(body: DocumentCreate):
    if body.id is not None:
        doc = await update_document(body.id, body.title, body.template_ref)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        doc_id = doc.id
    else:
        doc = await create_document(body.title, body.template_ref)
        doc_id = doc.id

    path = _content_path(doc_id)
    async with aiofiles.open(path, "w") as f:
        await f.write(json.dumps(body.content, indent=2))

    return DocumentSaveResponse(id=doc_id, title=doc.title)
