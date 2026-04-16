from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.message import Message

router = APIRouter(prefix="/messages", tags=["Messages"])


class SendMessageRequest(BaseModel):
    receiver_id: str
    service_id: str | None = None
    content: str


@router.post("")
async def send_message(
    data: SendMessageRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    import uuid
    msg = Message(
        sender_id=user.id,
        receiver_id=uuid.UUID(data.receiver_id),
        service_id=uuid.UUID(data.service_id) if data.service_id else None,
        content=data.content,
    )
    db.add(msg)
    await db.commit()
    return {"id": str(msg.id), "message": "Sent"}


@router.get("/conversation/{other_user_id}")
async def get_conversation(
    other_user_id: str,
    service_id: str | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    import uuid
    other_id = uuid.UUID(other_user_id)

    query = select(Message).where(
        or_(
            and_(Message.sender_id == user.id, Message.receiver_id == other_id),
            and_(Message.sender_id == other_id, Message.receiver_id == user.id),
        )
    )
    if service_id:
        query = query.where(Message.service_id == uuid.UUID(service_id))

    query = query.order_by(Message.created_at.asc()).limit(50)
    result = await db.execute(query)
    msgs = result.scalars().all()

    return [
        {
            "id": str(m.id),
            "sender_id": str(m.sender_id),
            "content": m.content,
            "is_mine": m.sender_id == user.id,
            "created_at": m.created_at.isoformat(),
        }
        for m in msgs
    ]
