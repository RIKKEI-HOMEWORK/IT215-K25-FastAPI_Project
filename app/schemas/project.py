from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import ProjectMemberRole


class ProjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=255, description="Tên dự án")
    description: str | None = Field(default=None, description="Mô tả dự án")

    class Config:
        from_attributes = True


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255, description="Tên dự án")
    description: str | None = Field(default=None, description="Mô tả dự án")

    class Config:
        from_attributes = True


class ProjectResponse(ProjectBase):
    id: int = Field(description="Mã dự án")
    owner_id: int = Field(description="Mã chủ sở hữu")
    created_at: datetime = Field(description="Thời điểm tạo")


class ProjectMemberBase(BaseModel):
    role: ProjectMemberRole = Field(default=ProjectMemberRole.MEMBER, description="Vai trò trong dự án")

    class Config:
        from_attributes = True


class ProjectMemberCreate(ProjectMemberBase):
    user_id: int = Field(description="Mã người dùng được thêm vào dự án")


class ProjectMemberUpdate(BaseModel):
    role: ProjectMemberRole | None = Field(default=None, description="Vai trò trong dự án")

    class Config:
        from_attributes = True


class ProjectMemberResponse(ProjectMemberBase):
    project_id: int = Field(description="Mã dự án")
    user_id: int = Field(description="Mã người dùng")
    joined_at: datetime = Field(description="Thời điểm tham gia")
