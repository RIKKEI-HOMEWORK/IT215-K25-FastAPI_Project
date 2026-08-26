from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr = Field(description="Email đăng nhập")
    password: str = Field(min_length=1, description="Mật khẩu")


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1, description="Refresh token")


class TokenResponse(BaseModel):
    access_token: str = Field(description="Access token")
    refresh_token: str = Field(description="Refresh token")
    token_type: str = Field(default="bearer", description="Loại token")
