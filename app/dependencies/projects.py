from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.models.enums import ProjectMemberRole
from app.models.project import Project, ProjectMember
from app.models.user import User


def get_project(project_id: int, db: Session) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise NotFoundError("Không tìm thấy dự án")
    return project


def get_membership(db: Session, project_id: int, user_id: int) -> ProjectMember | None:
    return db.scalar(
        select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
    )


def require_project_member(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Project:
    project = get_project(project_id, db)
    membership = get_membership(db, project_id, current_user.id)
    if membership is None:
        raise ForbiddenError("Bạn không phải thành viên của dự án")
    return project


def require_project_owner(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Project:
    project = get_project(project_id, db)
    membership = get_membership(db, project_id, current_user.id)
    if membership is None or membership.role != ProjectMemberRole.OWNER:
        raise ForbiddenError("Yêu cầu quyền chủ sở hữu dự án")
    return project
