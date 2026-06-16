from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.common_schema import Message
from app.schemas.announcement_schema import AnnouncementCreate, AnnouncementRead, AnnouncementUpdate
from app.services.announcement_service import announcement_service

router = APIRouter(prefix="/announcements", tags=["announcements"])

def serialize(item):
    return AnnouncementRead(
        id=str(item.id), course_id=str(item.course_id), course_name=item.course.name if item.course else None,
        title=item.title, content=item.content, is_pinned=item.is_pinned,
        created_at=item.created_at, updated_at=item.updated_at,
    )

@router.get("", response_model=list[AnnouncementRead])
def list_announcements(course_id: str | None = None, db: Session = Depends(get_db)):
    return [serialize(a) for a in announcement_service.list_announcements(db, course_id)]

@router.post("", response_model=AnnouncementRead)
def create_announcement(payload: AnnouncementCreate, request: Request, db: Session = Depends(get_db)):
    return serialize(announcement_service.create_announcement(db, payload, request.state.user["id"]))

@router.patch("/{announcement_id}", response_model=AnnouncementRead)
def update_announcement(announcement_id: str, payload: AnnouncementUpdate, request: Request, db: Session = Depends(get_db)):
    return serialize(announcement_service.update_announcement(db, announcement_id, payload, request.state.user["id"]))

@router.delete("/{announcement_id}", response_model=Message)
def delete_announcement(announcement_id: str, request: Request, db: Session = Depends(get_db)):
    announcement_service.delete_announcement(db, announcement_id, request.state.user["id"])
    return {"message": "deleted"}

@router.post("/{announcement_id}/toggle-pin", response_model=AnnouncementRead)
def toggle_pin(announcement_id: str, request: Request, db: Session = Depends(get_db)):
    return serialize(announcement_service.toggle_pin(db, announcement_id, request.state.user["id"]))
