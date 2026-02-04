# Pydantic schemas for API request/response validation and serialization."""
from pydantic import BaseModel

class DocumentCreate(BaseModel):
    """Payload for creating or updating a document."""
    id: int | None = None
    title: str
    content: dict  # Quill Delta JSON with "ops" key
    template_ref: str | None = None


class DocumentResponse(BaseModel):
    """Full document (metadata + content) for GET /documents/{id}."""
    id: int
    title: str
    template_ref: str | None
    created_at: str
    updated_at: str
    content: dict


class DocumentListItem(BaseModel):
    """Document metadata only, for GET /documents list."""
    id: int
    title: str
    template_ref: str | None
    created_at: str | None
    updated_at: str | None


class DocumentSaveResponse(BaseModel):
    """Response after POST /documents (create or save)."""
    id: int
    title: str
