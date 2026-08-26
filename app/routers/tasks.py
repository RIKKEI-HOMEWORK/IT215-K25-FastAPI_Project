from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.projects import require_project_member
from app.dependencies.tasks import TaskAccess, require_task_member
from app.models.enums import TaskPriority, TaskStatus
from app.models.project import Project
from app.schemas.comment import AttachmentResponse, CommentCreate, CommentResponse
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate
from app.services.task_service import (
    add_attachment,
    add_comment,
    create_task,
    delete_task,
    list_project_tasks,
    update_task,
)

project_tasks_router = APIRouter(prefix="/projects/{project_id}/tasks", tags=["Công việc"])
tasks_router = APIRouter(prefix="/tasks", tags=["Công việc"])


@project_tasks_router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tạo công việc (thành viên dự án; người được giao phải thuộc dự án)",
)
def create_task_endpoint(
    payload: TaskCreate,
    project: Project = Depends(require_project_member),
    db: Session = Depends(get_db),
) -> TaskResponse:
    task = create_task(db, project, payload)
    return TaskResponse.model_validate(task)


@project_tasks_router.get(
    "",
    response_model=list[TaskResponse],
    summary="Danh sách công việc của dự án, có lọc, tìm kiếm và phân trang",
)
def list_tasks_endpoint(
    status_filter: TaskStatus | None = Query(default=None, alias="status", description="Lọc theo trạng thái"),
    priority: TaskPriority | None = Query(default=None, description="Lọc theo mức ưu tiên"),
    assignee_id: int | None = Query(default=None, description="Lọc theo người được giao"),
    search: str | None = Query(default=None, description="Tìm theo tiêu đề công việc"),
    limit: int = Query(default=50, ge=1, le=100, description="Số bản ghi tối đa"),
    offset: int = Query(default=0, ge=0, description="Vị trí bắt đầu"),
    project: Project = Depends(require_project_member),
    db: Session = Depends(get_db),
) -> list[TaskResponse]:
    tasks = list_project_tasks(
        db,
        project,
        status=status_filter,
        priority=priority,
        assignee_id=assignee_id,
        search=search,
        limit=limit,
        offset=offset,
    )
    return [TaskResponse.model_validate(task) for task in tasks]


@tasks_router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Lấy thông tin công việc (thành viên dự án)",
)
def get_task_endpoint(access: TaskAccess = Depends(require_task_member)) -> TaskResponse:
    return TaskResponse.model_validate(access.task)


@tasks_router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Cập nhật công việc (chủ sở hữu: mọi trường; người được giao: chỉ trạng thái)",
)
def update_task_endpoint(
    payload: TaskUpdate,
    access: TaskAccess = Depends(require_task_member),
    db: Session = Depends(get_db),
) -> TaskResponse:
    task = update_task(db, access.task, access.membership, access.user, payload)
    return TaskResponse.model_validate(task)


@tasks_router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Xóa công việc (chỉ chủ sở hữu dự án)",
)
def delete_task_endpoint(
    access: TaskAccess = Depends(require_task_member),
    db: Session = Depends(get_db),
) -> None:
    delete_task(db, access.task, access.membership)


@tasks_router.post(
    "/{task_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Thêm bình luận cho công việc (thành viên dự án)",
)
def add_comment_endpoint(
    payload: CommentCreate,
    access: TaskAccess = Depends(require_task_member),
    db: Session = Depends(get_db),
) -> CommentResponse:
    comment = add_comment(db, access.task, access.user, payload)
    return CommentResponse.model_validate(comment)


@tasks_router.post(
    "/{task_id}/attachments",
    response_model=AttachmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tải tệp đính kèm lên công việc (thành viên dự án)",
)
def add_attachment_endpoint(
    access: TaskAccess = Depends(require_task_member),
    db: Session = Depends(get_db),
    file: UploadFile = File(..., description="Tệp cần đính kèm"),
) -> AttachmentResponse:
    attachment = add_attachment(db, access.task, access.user, file)
    return AttachmentResponse.model_validate(attachment)
