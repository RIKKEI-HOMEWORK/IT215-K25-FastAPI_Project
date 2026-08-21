from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ProjectMemberRole


class ProjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    
    class Config():
        from_attributes=True


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    
    class Config():
        from_attributes=True


class ProjectResponse(ProjectBase):
    id: int
    owner_id: int
    created_at: datetime


class ProjectMemberBase(BaseModel):
    role: ProjectMemberRole = ProjectMemberRole.MEMBER
    class Config():
        from_attributes=True
        

class ProjectMemberCreate(ProjectMemberBase):
    user_id: int


class ProjectMemberUpdate(BaseModel):
    role: ProjectMemberRole | None = None
    class Config():
        from_attributes=True
        

class ProjectMemberResponse(ProjectMemberBase):
    project_id: int
    user_id: int
    joined_at: datetime
