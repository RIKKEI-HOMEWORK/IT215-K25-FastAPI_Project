from dataclasses import dataclass

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.dependencies.projects import get_membership
from app.models.project import ProjectMember
from app.models.task import Task
from app.models.user import User


@dataclass
class TaskAccess:
    task: Task
    membership: ProjectMember
    user: User


def get_task_or_404(task_id: int, db: Session) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise NotFoundError("Không tìm thấy công việc")
    return task


def require_task_member(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskAccess:
    task = get_task_or_404(task_id, db)
    membership = get_membership(db, task.project_id, current_user.id)
    if membership is None:
        raise ForbiddenError("Bạn không phải thành viên của dự án")
    return TaskAccess(task=task, membership=membership, user=current_user)
