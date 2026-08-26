from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, NotFoundError
from app.models.enums import ProjectMemberRole
from app.models.project import Project, ProjectMember
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectMemberCreate, ProjectUpdate


def create_project(db: Session, owner: User, payload: ProjectCreate) -> Project:
    project = Project(
        name=payload.name,
        description=payload.description,
        owner_id=owner.id,
    )
    db.add(project)
    db.flush()
    db.add(
        ProjectMember(
            project_id=project.id,
            user_id=owner.id,
            role=ProjectMemberRole.OWNER,
        )
    )
    db.commit()
    db.refresh(project)
    return project


def list_user_projects(db: Session, user: User) -> list[Project]:
    stmt = (
        select(Project)
        .join(ProjectMember, ProjectMember.project_id == Project.id)
        .where(ProjectMember.user_id == user.id)
        .order_by(Project.id)
    )
    return list(db.scalars(stmt).all())


def update_project(db: Session, project: Project, payload: ProjectUpdate) -> Project:
    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project: Project) -> None:
    db.delete(project)
    db.commit()


def list_project_members(db: Session, project: Project) -> list[ProjectMember]:
    stmt = (
        select(ProjectMember)
        .where(ProjectMember.project_id == project.id)
        .order_by(ProjectMember.joined_at, ProjectMember.user_id)
    )
    return list(db.scalars(stmt).all())


def add_project_member(
    db: Session,
    project: Project,
    payload: ProjectMemberCreate,
) -> ProjectMember:
    user = db.get(User, payload.user_id)
    if user is None:
        raise NotFoundError("Không tìm thấy người dùng")
    if not user.is_active:
        raise BadRequestError("Không thể thêm người dùng đã bị vô hiệu hóa")

    existing = db.scalar(
        select(ProjectMember).where(
            ProjectMember.project_id == project.id,
            ProjectMember.user_id == payload.user_id,
        )
    )
    if existing is not None:
        raise BadRequestError("Người dùng đã là thành viên của dự án")

    member = ProjectMember(
        project_id=project.id,
        user_id=payload.user_id,
        role=payload.role,
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def remove_project_member(db: Session, project: Project, user_id: int) -> None:
    member = db.scalar(
        select(ProjectMember).where(
            ProjectMember.project_id == project.id,
            ProjectMember.user_id == user_id,
        )
    )
    if member is None:
        raise NotFoundError("Không tìm thấy thành viên dự án")

    if member.role == ProjectMemberRole.OWNER:
        owner_count = db.scalar(
            select(func.count())
            .select_from(ProjectMember)
            .where(
                ProjectMember.project_id == project.id,
                ProjectMember.role == ProjectMemberRole.OWNER,
            )
        )
        if owner_count == 1:
            raise BadRequestError("Không thể xóa chủ sở hữu cuối cùng của dự án")

        if project.owner_id == user_id:
            next_owner = db.scalar(
                select(ProjectMember).where(
                    ProjectMember.project_id == project.id,
                    ProjectMember.role == ProjectMemberRole.OWNER,
                    ProjectMember.user_id != user_id,
                )
            )
            if next_owner is not None:
                project.owner_id = next_owner.user_id

    db.delete(member)
    db.commit()
