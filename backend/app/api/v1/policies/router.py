import os
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.exceptions import NotFoundError, ForbiddenError
from app.db.session import get_db
from app.models.user import User
from app.models.policy import PolicyDocument

router = APIRouter(prefix="/policies", tags=["Policies"])

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "uploads", "policies")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("")
async def upload_policy(
    title: str = Form(...),
    doc_type: str = Form(...),  # liability, termination, privacy, nda, sla, other
    description: str = Form(""),
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Save file
    ext = os.path.splitext(file.filename or "doc.pdf")[1]
    stored_name = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(UPLOAD_DIR, stored_name)

    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    doc = PolicyDocument(
        user_id=user.id,
        title=title,
        doc_type=doc_type,
        filename=stored_name,
        file_size=len(content),
        description=description or None,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    return {
        "id": str(doc.id),
        "title": doc.title,
        "doc_type": doc.doc_type,
        "filename": file.filename,
        "file_size": doc.file_size,
        "created_at": doc.created_at.isoformat(),
    }


@router.get("")
async def list_policies(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(PolicyDocument)
        .where(PolicyDocument.user_id == user.id)
        .order_by(PolicyDocument.created_at.desc())
    )
    docs = result.scalars().all()

    return [
        {
            "id": str(d.id),
            "title": d.title,
            "doc_type": d.doc_type,
            "file_size": d.file_size,
            "description": d.description,
            "created_at": d.created_at.isoformat(),
        }
        for d in docs
    ]


@router.get("/{policy_id}/download")
async def download_policy(
    policy_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(PolicyDocument).where(PolicyDocument.id == policy_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise NotFoundError("Policy document not found")
    if doc.user_id != user.id:
        raise ForbiddenError("Not authorized")

    filepath = os.path.join(UPLOAD_DIR, doc.filename)
    if not os.path.exists(filepath):
        raise NotFoundError("File not found on disk")

    return FileResponse(filepath, media_type="application/pdf", filename=doc.title + ".pdf")


@router.delete("/{policy_id}")
async def delete_policy(
    policy_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(PolicyDocument).where(PolicyDocument.id == policy_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise NotFoundError("Policy document not found")
    if doc.user_id != user.id:
        raise ForbiddenError("Not authorized")

    filepath = os.path.join(UPLOAD_DIR, doc.filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    await db.delete(doc)
    await db.commit()
    return {"message": "Policy deleted"}
