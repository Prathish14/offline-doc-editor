from datetime import datetime
from sqlalchemy import select
from backend.models import AsyncSessionLocal, Document

# Return all documents ordered by updated_at desc.
async def get_documents_list() -> list[Document]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Document).order_by(Document.updated_at.desc())
        )
        return list(result.scalars().all())
    

# Return document by id or None if not found.
async def get_document_by_id(doc_id: int) -> Document | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Document).where(Document.id == doc_id))
        return result.scalars().one_or_none()
    

# Create a new document and return it.
async def create_document(title: str, template_ref: str | None = None) -> Document:
    async with AsyncSessionLocal() as session:
        doc = Document(title=title, template_ref=template_ref)
        session.add(doc)
        await session.commit()
        await session.refresh(doc)
        return doc
    

# Update document by id. Return updated document or None if not found
async def update_document(
    doc_id: int, title: str, template_ref: str | None = None
) -> Document | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Document).where(Document.id == doc_id))
        doc = result.scalars().one_or_none()
        if not doc:
            return None
        doc.title = title
        doc.template_ref = template_ref
        doc.updated_at = datetime.utcnow()
        await session.commit()
        await session.refresh(doc)
        return doc
