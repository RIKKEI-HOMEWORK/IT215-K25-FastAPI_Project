from datetime import datetime

from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000, description="Nội dung bình luận")

    class Config:
        from_attributes = True


class CommentResponse(BaseModel):
    id: int = Field(description="Mã bình luận")
    task_id: int = Field(description="Mã công việc")
    author_id: int = Field(description="Mã người viết")
    content: str = Field(description="Nội dung bình luận")
    created_at: datetime = Field(description="Thời điểm tạo")

    class Config:
        from_attributes = True


class AttachmentResponse(BaseModel):
    id: int = Field(description="Mã tệp đính kèm")
    task_id: int = Field(description="Mã công việc")
    uploader_id: int = Field(description="Mã người tải lên")
    original_filename: str = Field(description="Tên tệp gốc")
    stored_filename: str = Field(description="Tên tệp lưu trữ")
    content_type: str | None = Field(default=None, description="Kiểu nội dung")
    file_path: str = Field(description="Đường dẫn tệp")
    created_at: datetime = Field(description="Thời điểm tạo")

    class Config:
        from_attributes = True
