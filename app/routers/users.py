from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.auth import get_current_admin, get_current_user
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.user import UserResponse
from app.services.auth_service import list_users

router = APIRouter(prefix="/users", tags=["Người dùng"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Lấy hồ sơ người dùng hiện tại",
)
def read_me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.get(
    "",
    response_model=list[UserResponse],
    summary="Danh sách người dùng (quản trị viên)",
)
def read_users(
    search: str | None = Query(default=None, description="Tìm theo email hoặc họ tên"),
    role: UserRole | None = Query(default=None, description="Lọc theo vai trò"),
    is_active: bool | None = Query(default=None, description="Lọc theo trạng thái hoạt động"),
    limit: int = Query(default=50, ge=1, le=100, description="Số bản ghi tối đa"),
    offset: int = Query(default=0, ge=0, description="Vị trí bắt đầu"),
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
) -> list[UserResponse]:
    users = list_users(
        db,
        search=search,
        role=role,
        is_active=is_active,
        limit=limit,
        offset=offset,
    )
    return [UserResponse.model_validate(user) for user in users]
