from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.core.security import hash_password
from app.db.database import Base, SessionLocal, engine
from app.models import Project, ProjectMember, Task, TaskComment, User
from app.models.enums import ProjectMemberRole, TaskPriority, TaskStatus, UserRole

SEED_PASSWORD = "Password123"


def get_or_create_user(db, *, email: str, full_name: str, role: UserRole) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if user is not None:
        return user
    user = User(
        email=email,
        full_name=full_name,
        password_hash=hash_password(SEED_PASSWORD),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin = get_or_create_user(
            db,
            email="admin@example.com",
            full_name="Quản trị hệ thống",
            role=UserRole.ADMIN,
        )
        alice = get_or_create_user(
            db,
            email="alice@example.com",
            full_name="Alice Nguyen",
            role=UserRole.USER,
        )
        bob = get_or_create_user(
            db,
            email="bob@example.com",
            full_name="Bob Tran",
            role=UserRole.USER,
        )
        carol = get_or_create_user(
            db,
            email="carol@example.com",
            full_name="Carol Le",
            role=UserRole.USER,
        )
        db.flush()

        project = db.scalar(select(Project).where(Project.name == "Thiết kế lại website"))
        if project is None:
            project = Project(
                name="Thiết kế lại website",
                description="Dự án mẫu cho API quản lý dự án nhóm",
                owner_id=alice.id,
            )
            db.add(project)
            db.flush()
            db.add_all(
                [
                    ProjectMember(
                        project_id=project.id,
                        user_id=alice.id,
                        role=ProjectMemberRole.OWNER,
                    ),
                    ProjectMember(
                        project_id=project.id,
                        user_id=bob.id,
                        role=ProjectMemberRole.MEMBER,
                    ),
                    ProjectMember(
                        project_id=project.id,
                        user_id=carol.id,
                        role=ProjectMemberRole.MEMBER,
                    ),
                ]
            )

        existing_task = db.scalar(
            select(Task).where(
                Task.project_id == project.id,
                Task.title == "Phác thảo wireframe trang chủ",
            )
        )
        if existing_task is None:
            now = datetime.now(timezone.utc)
            task_wireframe = Task(
                project_id=project.id,
                title="Phác thảo wireframe trang chủ",
                description="Tạo wireframe độ trung thực thấp cho trang chủ mới.",
                assignee_id=bob.id,
                status=TaskStatus.IN_PROGRESS,
                priority=TaskPriority.HIGH,
                due_date=now + timedelta(days=7),
            )
            task_copy = Task(
                project_id=project.id,
                title="Viết nội dung trang đích",
                description="Soạn nội dung marketing cho phần hero.",
                assignee_id=carol.id,
                status=TaskStatus.TODO,
                priority=TaskPriority.MEDIUM,
                due_date=now + timedelta(days=10),
            )
            task_done = Task(
                project_id=project.id,
                title="Thiết lập môi trường staging",
                description="Cấp môi trường staging và chia sẻ thông tin truy cập với nhóm.",
                assignee_id=alice.id,
                status=TaskStatus.DONE,
                priority=TaskPriority.LOW,
                due_date=now - timedelta(days=1),
            )
            db.add_all([task_wireframe, task_copy, task_done])
            db.flush()
            db.add(
                TaskComment(
                    task_id=task_wireframe.id,
                    author_id=alice.id,
                    content="Vui lòng gửi bản nháp đầu tiên trước thứ Sáu.",
                )
            )

        db.commit()
        print("Đã tạo dữ liệu mẫu.")
        print(f"  Quản trị : {admin.email} / {SEED_PASSWORD}")
        print(f"  Người dùng : {alice.email}, {bob.email}, {carol.email} / {SEED_PASSWORD}")
        print("  Dự án: Thiết kế lại website (chủ sở hữu: Alice, thành viên: Bob, Carol)")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
