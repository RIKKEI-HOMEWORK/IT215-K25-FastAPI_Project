from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import TaskPriority, TaskStatus


class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=255, description="Tiêu đề công việc")
    description: str | None = Field(default=None, description="Mô tả công việc")
    assignee_id: int | None = Field(default=None, description="Mã người được giao")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="Trạng thái công việc")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Mức ưu tiên")
    due_date: datetime | None = Field(default=None, description="Hạn hoàn thành")

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255, description="Tiêu đề công việc")
    description: str | None = Field(default=None, description="Mô tả công việc")
    assignee_id: int | None = Field(default=None, description="Mã người được giao")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="Trạng thái công việc")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Mức ưu tiên")
    due_date: datetime | None = Field(default=None, description="Hạn hoàn thành")

    class Config:
        from_attributes = True


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255, description="Tiêu đề công việc")
    description: str | None = Field(default=None, description="Mô tả công việc")
    assignee_id: int | None = Field(default=None, description="Mã người được giao")
    status: TaskStatus | None = Field(default=None, description="Trạng thái công việc")
    priority: TaskPriority | None = Field(default=None, description="Mức ưu tiên")
    due_date: datetime | None = Field(default=None, description="Hạn hoàn thành")

    class Config:
        from_attributes = True


class TaskResponse(TaskBase):
    id: int = Field(description="Mã công việc")
    project_id: int = Field(description="Mã dự án")
    created_at: datetime = Field(description="Thời điểm tạo")
