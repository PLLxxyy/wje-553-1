from fastapi import HTTPException
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.models.announcement import Announcement
from app.schemas.announcement_schema import AnnouncementCreate, AnnouncementUpdate
from .audit_service import audit_service

class AnnouncementService:
    def list_announcements(self, db: Session, course_id: str | None = None):
        query = db.query(Announcement)
        if course_id:
            query = query.filter(Announcement.course_id == course_id)
        return query.order_by(desc(Announcement.is_pinned), desc(Announcement.created_at)).all()

    def get_announcement(self, db: Session, announcement_id: str) -> Announcement:
        item = db.get(Announcement, announcement_id)
        if not item:
            raise HTTPException(status_code=404, detail="Announcement not found")
        return item

    def create_announcement(self, db: Session, payload: AnnouncementCreate, user_id=None) -> Announcement:
        item = Announcement(**payload.model_dump())
        db.add(item); db.commit(); db.refresh(item)
        audit_service.log(db, "announcement.create", "Announcement", str(item.id), user_id=user_id, after_data={"title": item.title})
        return item

    def update_announcement(self, db: Session, announcement_id: str, payload: AnnouncementUpdate, user_id=None) -> Announcement:
        item = self.get_announcement(db, announcement_id)
        before = {"title": item.title, "is_pinned": item.is_pinned}
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(item, key, value)
        db.commit(); db.refresh(item)
        audit_service.log(db, "announcement.update", "Announcement", str(item.id), user_id=user_id, before_data=before, after_data=payload.model_dump(exclude_unset=True, mode="json"))
        return item

    def delete_announcement(self, db: Session, announcement_id: str, user_id=None) -> None:
        item = self.get_announcement(db, announcement_id)
        audit_service.log(db, "announcement.delete", "Announcement", str(item.id), user_id=user_id, before_data={"title": item.title})
        db.delete(item); db.commit()

    def toggle_pin(self, db: Session, announcement_id: str, user_id=None) -> Announcement:
        item = self.get_announcement(db, announcement_id)
        before = {"is_pinned": item.is_pinned}
        item.is_pinned = not item.is_pinned
        db.commit(); db.refresh(item)
        audit_service.log(db, "announcement.toggle_pin", "Announcement", str(item.id), user_id=user_id, before_data=before, after_data={"is_pinned": item.is_pinned})
        return item

announcement_service = AnnouncementService()
