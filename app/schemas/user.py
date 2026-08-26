from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.enums import UserRole


class UserBase(BaseModel):
    email: EmailStr = Field(description="Email người dùng")
    full_name: str = Field(min_length=1, max_length=255, description="Họ và tên")

    class Config:
        from_attributes = True


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128, description="Mật khẩu (tối thiểu 8 ký tự)")


class UserUpdate(BaseModel):
    email: EmailStr | None = Field(default=None, description="Email người dùng")
    full_name: str | None = Field(default=None, min_length=1, max_length=255, description="Họ và tên")
    role: UserRole | None = Field(default=None, description="Vai trò hệ thống")
    is_active: bool | None = Field(default=None, description="Trạng thái hoạt động")
    password: str | None = Field(default=None, min_length=8, max_length=128, description="Mật khẩu mới")

    class Config:
        from_attributes = True


class UserResponse(UserBase):
    id: int = Field(description="Mã người dùng")
    role: UserRole = Field(description="Vai trò hệ thống")
    is_active: bool = Field(description="Trạng thái hoạt động")
    created_at: datetime = Field(description="Thời điểm tạo")
