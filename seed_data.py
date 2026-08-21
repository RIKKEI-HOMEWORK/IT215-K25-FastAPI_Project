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
            full_name="System Admin",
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

        project = db.scalar(select(Project).where(Project.name == "Website Redesign"))
        if project is None:
            project = Project(
                name="Website Redesign",
                description="Sample project for the Team Project Management API",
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
                Task.title == "Draft homepage wireframes",
            )
        )
        if existing_task is None:
            now = datetime.now(timezone.utc)
            task_wireframe = Task(
                project_id=project.id,
                title="Draft homepage wireframes",
                description="Create low-fidelity wireframes for the new homepage.",
                assignee_id=bob.id,
                status=TaskStatus.IN_PROGRESS,
                priority=TaskPriority.HIGH,
                due_date=now + timedelta(days=7),
            )
            task_copy = Task(
                project_id=project.id,
                title="Write landing page copy",
                description="Draft marketing copy for the hero section.",
                assignee_id=carol.id,
                status=TaskStatus.TODO,
                priority=TaskPriority.MEDIUM,
                due_date=now + timedelta(days=10),
            )
            task_done = Task(
                project_id=project.id,
                title="Set up staging environment",
                description="Provision staging and share credentials with the team.",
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
                    content="Please share the first draft by Friday.",
                )
            )

        db.commit()
        print("Seed completed.")
        print(f"  Admin : {admin.email} / {SEED_PASSWORD}")
        print(f"  Users : {alice.email}, {bob.email}, {carol.email} / {SEED_PASSWORD}")
        print("  Project: Website Redesign (owner: Alice, members: Bob, Carol)")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
