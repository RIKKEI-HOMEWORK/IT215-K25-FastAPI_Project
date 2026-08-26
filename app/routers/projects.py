from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.dependencies.projects import require_project_member, require_project_owner
from app.models.project import Project
from app.models.user import User
from app.schemas.project import (
    ProjectCreate,
    ProjectMemberCreate,
    ProjectMemberResponse,
    ProjectResponse,
    ProjectUpdate,
)
from app.services.project_service import (
    add_project_member,
    create_project,
    delete_project,
    list_project_members,
    list_user_projects,
    remove_project_member,
    update_project,
)

router = APIRouter(prefix="/projects", tags=["Dự án"])


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tạo dự án và trở thành chủ sở hữu",
)
def create_project_endpoint(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProjectResponse:
    project = create_project(db, current_user, payload)
    return ProjectResponse.model_validate(project)


@router.get(
    "",
    response_model=list[ProjectResponse],
    summary="Danh sách dự án mà người dùng hiện tại tham gia",
)
def list_projects_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ProjectResponse]:
    projects = list_user_projects(db, current_user)
    return [ProjectResponse.model_validate(project) for project in projects]


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Lấy thông tin dự án (thành viên dự án)",
)
def get_project_endpoint(
    project: Project = Depends(require_project_member),
) -> ProjectResponse:
    return ProjectResponse.model_validate(project)


@router.patch(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Cập nhật dự án (chủ sở hữu dự án)",
)
def update_project_endpoint(
    payload: ProjectUpdate,
    project: Project = Depends(require_project_owner),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    updated = update_project(db, project, payload)
    return ProjectResponse.model_validate(updated)


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Xóa dự án (chủ sở hữu dự án)",
)
def delete_project_endpoint(
    project: Project = Depends(require_project_owner),
    db: Session = Depends(get_db),
) -> None:
    delete_project(db, project)


@router.get(
    "/{project_id}/members",
    response_model=list[ProjectMemberResponse],
    summary="Danh sách thành viên dự án (thành viên dự án)",
)
def list_members_endpoint(
    project: Project = Depends(require_project_member),
    db: Session = Depends(get_db),
) -> list[ProjectMemberResponse]:
    members = list_project_members(db, project)
    return [ProjectMemberResponse.model_validate(member) for member in members]


@router.post(
    "/{project_id}/members",
    response_model=ProjectMemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Thêm thành viên dự án (chủ sở hữu dự án)",
)
def add_member_endpoint(
    payload: ProjectMemberCreate,
    project: Project = Depends(require_project_owner),
    db: Session = Depends(get_db),
) -> ProjectMemberResponse:
    member = add_project_member(db, project, payload)
    return ProjectMemberResponse.model_validate(member)


@router.delete(
    "/{project_id}/members/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Xóa thành viên dự án (chủ sở hữu; không xóa được chủ sở hữu cuối cùng)",
)
def remove_member_endpoint(
    user_id: int,
    project: Project = Depends(require_project_owner),
    db: Session = Depends(get_db),
) -> None:
    remove_project_member(db, project, user_id)
