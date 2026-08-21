from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000)

    class Config():
        from_attributes=True

class CommentResponse(BaseModel):
    id: int
    task_id: int
    author_id: int
    content: str
    created_at: datetime

    class Config():
            from_attributes=True

class AttachmentResponse(BaseModel):
    id: int
    task_id: int
    uploader_id: int
    original_filename: str
    stored_filename: str
    content_type: str | None
    file_path: str
    created_at: datetime

    class Config():
        from_attributes=True