from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import TOKEN_TYPE_ACCESS, decode_token
from app.db.database import get_db
from app.models.enums import UserRole
from app.models.user import User

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials
    
    try:
        payload = decode_token(token)
    except ValueError as exc:
        raise UnauthorizedError() from exc

    if payload.get("type") != TOKEN_TYPE_ACCESS:
        raise UnauthorizedError("Loại token không hợp lệ")

    subject = payload.get("sub")
    if subject is None:
        raise UnauthorizedError()

    try:
        user_id = int(subject)
    except (TypeError, ValueError) as exc:
        raise UnauthorizedError() from exc

    user = db.get(User, user_id)
    if user is None:
        raise UnauthorizedError()
    if not user.is_active:
        raise ForbiddenError("Tài khoản đã bị vô hiệu hóa")
    return user


class RequireRoles:
    def __init__(self, *roles: UserRole) -> None:
        self.roles = roles

    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in self.roles:
            raise ForbiddenError()
        return current_user


require_roles = RequireRoles


def get_current_admin(current_user: User = Depends(RequireRoles(UserRole.ADMIN))) -> User:
    return current_user
