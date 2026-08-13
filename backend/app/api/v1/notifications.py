"""Notifications API router."""
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select, update

from app.api.deps import CurrentUser, DBSession
from app.models.models import Notification
from app.schemas.schemas import MessageResponse

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("")
async def list_notifications(current_user: CurrentUser, db: DBSession, unread_only: bool = False):
    """List notifications for the current user."""
    q = select(Notification).where(Notification.user_id == current_user.id)
    if unread_only:
        q = q.where(Notification.is_read == False)
    q = q.order_by(Notification.created_at.desc()).limit(50)
    result = await db.execute(q)
    notifications = result.scalars().all()
    return [
        {
            "id": str(n.id),
            "type": n.type.value,
            "title": n.title,
            "body": n.body,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat(),
        }
        for n in notifications
    ]


@router.put("/{notification_id}/read", response_model=MessageResponse)
async def mark_read(notification_id: uuid.UUID, current_user: CurrentUser, db: DBSession):
    """Mark a notification as read."""
    await db.execute(
        update(Notification)
        .where(Notification.id == notification_id, Notification.user_id == current_user.id)
        .values(is_read=True)
    )
    await db.commit()
    return {"message": "Notification marked as read."}


@router.put("/read-all", response_model=MessageResponse)
async def mark_all_read(current_user: CurrentUser, db: DBSession):
    """Mark all notifications as read."""
    await db.execute(
        update(Notification)
        .where(Notification.user_id == current_user.id, Notification.is_read == False)
        .values(is_read=True)
    )
    await db.commit()
    return {"message": "All notifications marked as read."}
