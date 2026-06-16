from datetime import datetime
from uuid import UUID
from pydantic import BaseModel

class AnnouncementBase(BaseModel):
    course_id: UUID
    title: str
    content: str
    is_pinned: bool = False

class AnnouncementCreate(BaseModel):
    course_id: UUID
    title: str
    content: str
    is_pinned: bool = False

class AnnouncementUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    is_pinned: bool | None = None

class AnnouncementRead(AnnouncementBase):
    id: UUID
    course_name: str | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
