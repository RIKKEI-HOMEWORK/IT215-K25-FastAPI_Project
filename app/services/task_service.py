from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BadRequestError, ForbiddenError
from app.dependencies.projects import get_membership
from app.models.enums import ProjectMemberRole, TaskPriority, TaskStatus
from app.models.project import Project, ProjectMember
from app.models.task import Task, TaskAttachment, TaskComment
from app.models.user import User
from app.schemas.comment import CommentCreate
from app.schemas.task import TaskCreate, TaskUpdate

ASSIGNEE_PATCH_FIELDS = {"status"}


def ensure_assignee_in_project(db: Session, project_id: int, assignee_id: int | None) -> None:
    if assignee_id is None:
        return
    membership = get_membership(db, project_id, assignee_id)
    if membership is None:
        raise BadRequestError("Người được giao việc phải là thành viên dự án")


def create_task(db: Session, project: Project, payload: TaskCreate) -> Task:
    ensure_assignee_in_project(db, project.id, payload.assignee_id)
    task = Task(
        project_id=project.id,
        title=payload.title,
        description=payload.description,
        assignee_id=payload.assignee_id,
        status=payload.status,
        priority=payload.priority,
        due_date=payload.due_date,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def list_project_tasks(
    db: Session,
    project: Project,
    *,
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    assignee_id: int | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Task]:
    stmt = select(Task).where(Task.project_id == project.id)
    if status is not None:
        stmt = stmt.where(Task.status == status)
    if priority is not None:
        stmt = stmt.where(Task.priority == priority)
    if assignee_id is not None:
        stmt = stmt.where(Task.assignee_id == assignee_id)
    if search:
        stmt = stmt.where(Task.title.like(f"%{search}%"))
    stmt = stmt.order_by(Task.id).offset(offset).limit(limit)
    return list(db.scalars(stmt).all())


def _assert_can_update_task(
    membership: ProjectMember,
    user: User,
    task: Task,
    fields: set[str],
) -> None:
    if membership.role == ProjectMemberRole.OWNER:
        return
    if task.assignee_id == user.id and fields.issubset(ASSIGNEE_PATCH_FIELDS):
        return
    raise ForbiddenError("Không đủ quyền để cập nhật công việc này")


def _assert_can_delete_task(membership: ProjectMember) -> None:
    if membership.role != ProjectMemberRole.OWNER:
        raise ForbiddenError("Chỉ chủ sở hữu dự án mới được xóa công việc")


def update_task(
    db: Session,
    task: Task,
    membership: ProjectMember,
    user: User,
    payload: TaskUpdate,
) -> Task:
    data = payload.model_dump(exclude_unset=True)
    _assert_can_update_task(membership, user, task, set(data.keys()))
    if "assignee_id" in data:
        ensure_assignee_in_project(db, task.project_id, data["assignee_id"])
    for field, value in data.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task, membership: ProjectMember) -> None:
    _assert_can_delete_task(membership)
    db.delete(task)
    db.commit()


def add_comment(db: Session, task: Task, author: User, payload: CommentCreate) -> TaskComment:
    comment = TaskComment(
        task_id=task.id,
        author_id=author.id,
        content=payload.content,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def add_attachment(db: Session, task: Task, uploader: User, file: UploadFile) -> TaskAttachment:
    if not file.filename:
        raise BadRequestError("Tên tệp là bắt buộc")

    contents = file.file.read()
    if not contents:
        raise BadRequestError("Tệp tải lên đang trống")
    if len(contents) > settings.MAX_UPLOAD_BYTES:
        raise BadRequestError("Tệp vượt quá dung lượng tối đa cho phép")

    original_name = Path(file.filename).name
    stored_name = f"{uuid4().hex}_{original_name}"
    dest_dir = Path(settings.UPLOAD_DIR) / "tasks" / str(task.id)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / stored_name
    dest_path.write_bytes(contents)

    attachment = TaskAttachment(
        task_id=task.id,
        uploader_id=uploader.id,
        original_filename=original_name,
        stored_filename=stored_name,
        content_type=file.content_type,
        file_path=str(dest_path).replace("\\", "/"),
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment
