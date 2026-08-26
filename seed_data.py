from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.core.security import hash_password
from app.db.database import Base, SessionLocal, engine
from app.models import Project, ProjectMember, Task, TaskComment, User
from app.models.enums import ProjectMemberRole, TaskPriority, TaskStatus, UserRole

SEED_PASSWORD = "Password123"


def get_or_create_user(
    db, *, email: str, full_name: str, role: UserRole, is_active: bool = True
) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if user is not None:
        return user
    user = User(
        email=email,
        full_name=full_name,
        password_hash=hash_password(SEED_PASSWORD),
        role=role,
        is_active=is_active,
    )
    db.add(user)
    db.flush()
    return user


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)

        # -------------------------------------------------------------
        # 1. TẠO TÀI KHOẢN NGƯỜI DÙNG (USERS)
        # -------------------------------------------------------------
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
        david = get_or_create_user(
            db,
            email="david@example.com",
            full_name="David Pham (Free User)",
            role=UserRole.USER,
        )
        inactive_user = get_or_create_user(
            db,
            email="banned@example.com",
            full_name="Banned User",
            role=UserRole.USER,
            is_active=False,
        )
        db.flush()

        # -------------------------------------------------------------
        # 2. DỰ ÁN 1: "Thiết kế lại website" (Owner: Alice)
        # -------------------------------------------------------------
        proj1 = db.scalar(
            select(Project).where(Project.name == "Thiết kế lại website")
        )
        if proj1 is None:
            proj1 = Project(
                name="Thiết kế lại website",
                description="Dự án cải tổ toàn bộ giao diện và luồng người dùng website.",
                owner_id=alice.id,
            )
            db.add(proj1)
            db.flush()

            db.add_all(
                [
                    ProjectMember(
                        project_id=proj1.id,
                        user_id=alice.id,
                        role=ProjectMemberRole.OWNER,
                    ),
                    ProjectMember(
                        project_id=proj1.id,
                        user_id=bob.id,
                        role=ProjectMemberRole.MEMBER,
                    ),
                    ProjectMember(
                        project_id=proj1.id,
                        user_id=carol.id,
                        role=ProjectMemberRole.MEMBER,
                    ),
                ]
            )
            db.flush()

            # Tasks cho Dự án 1
            t1 = Task(
                project_id=proj1.id,
                title="Phác thảo wireframe trang chủ",
                description="Tạo wireframe độ trung thực thấp cho trang chủ mới.",
                assignee_id=bob.id,
                status=TaskStatus.IN_PROGRESS,
                priority=TaskPriority.HIGH,
                due_date=now + timedelta(days=7),
            )
            t2 = Task(
                project_id=proj1.id,
                title="Viết nội dung trang đích",
                description="Soạn nội dung marketing cho phần hero và tính năng.",
                assignee_id=carol.id,
                status=TaskStatus.TODO,
                priority=TaskPriority.MEDIUM,
                due_date=now + timedelta(days=10),
            )
            t3 = Task(
                project_id=proj1.id,
                title="Thiết lập môi trường staging",
                description="Cấp môi trường staging và chia sẻ thông tin truy cập.",
                assignee_id=alice.id,
                status=TaskStatus.DONE,
                priority=TaskPriority.LOW,
                due_date=now - timedelta(days=2),
            )
            t4 = Task(
                project_id=proj1.id,
                title="Khắc phục lỗi bảo mật SSL",
                description="Chứng chỉ SSL staging sắp hết hạn cần gia hạn gấp.",
                assignee_id=bob.id,
                status=TaskStatus.IN_PROGRESS,
                priority=TaskPriority.HIGH,
                due_date=now - timedelta(days=1),
            )
            t5 = Task(
                project_id=proj1.id,
                title="Nghiên cứu thị trường và đối thủ",
                description="Task backlog chưa có người phụ trách.",
                assignee_id=None,
                status=TaskStatus.TODO,
                priority=TaskPriority.LOW,
                due_date=now + timedelta(days=15),
            )
            db.add_all([t1, t2, t3, t4, t5])
            db.flush()

            db.add_all(
                [
                    TaskComment(
                        task_id=t1.id,
                        author_id=alice.id,
                        content="Vui lòng gửi bản nháp đầu tiên trước thứ Sáu.",
                    ),
                    TaskComment(
                        task_id=t1.id,
                        author_id=bob.id,
                        content="Đã rõ, em đang hoàn thiện phần Navbar và Footer.",
                    ),
                ]
            )

        # -------------------------------------------------------------
        # 3. DỰ ÁN 2: "Xây dựng ứng dụng Mobile" (Owner: Bob)
        # -------------------------------------------------------------
        proj2 = db.scalar(
            select(Project).where(Project.name == "Xây dựng ứng dụng Mobile")
        )
        if proj2 is None:
            proj2 = Project(
                name="Xây dựng ứng dụng Mobile",
                description="Ứng dụng Flutter đa nền tảng iOS & Android.",
                owner_id=bob.id,
            )
            db.add(proj2)
            db.flush()

            db.add_all(
                [
                    ProjectMember(
                        project_id=proj2.id,
                        user_id=bob.id,
                        role=ProjectMemberRole.OWNER,
                    ),
                    ProjectMember(
                        project_id=proj2.id,
                        user_id=alice.id,
                        role=ProjectMemberRole.MEMBER,
                    ),
                ]
            )
            db.flush()

            t_mob1 = Task(
                project_id=proj2.id,
                title="Khởi tạo kiến trúc Flutter Bloc",
                description="Thiết lập cấu trúc thư mục và quản lý state theo chuẩn Bloc.",
                assignee_id=bob.id,
                status=TaskStatus.DONE,
                priority=TaskPriority.HIGH,
                due_date=now - timedelta(days=3),
            )
            t_mob2 = Task(
                project_id=proj2.id,
                title="Tích hợp API Đăng nhập JWT",
                description="Gọi API backend và lưu access_token an toàn vào Storage.",
                assignee_id=alice.id,
                status=TaskStatus.IN_PROGRESS,
                priority=TaskPriority.HIGH,
                due_date=now + timedelta(days=3),
            )
            db.add_all([t_mob1, t_mob2])

        # -------------------------------------------------------------
        # 4. DỰ ÁN 3: "Dự án Rỗng" (Owner: Carol)
        # -------------------------------------------------------------
        proj3 = db.scalar(select(Project).where(Project.name == "Dự án Rỗng"))
        if proj3 is None:
            proj3 = Project(
                name="Dự án Rỗng",
                description="Dự án mới tạo chưa có thành viên nào khác ngoài Owner.",
                owner_id=carol.id,
            )
            db.add(proj3)
            db.flush()
            db.add(
                ProjectMember(
                    project_id=proj3.id,
                    user_id=carol.id,
                    role=ProjectMemberRole.OWNER,
                )
            )

        db.commit()

        print("=" * 60)
        print("-> KHỞI TẠO DỮ LIỆU MẪU THÀNH CÔNG!")
        print("=" * 60)
        print("1. Danh sách Users (Mật khẩu: Password123):")
        print("   - Admin        : admin@example.com (Role: ADMIN)")
        print("   - User 1 (Alice): alice@example.com (Owner Proj 1, Member Proj 2)")
        print("   - User 2 (Bob)  : bob@example.com   (Owner Proj 2, Member Proj 1)")
        print("   - User 3 (Carol): carol@example.com (Owner Proj 3, Member Proj 1)")
        print("   - User 4 (David): david@example.com (Chưa tham gia dự án nào)")
        print("   - Inactive User: banned@example.com (Tài khoản bị khóa)")
        print("\n2. Danh sách Dự án:")
        print("   - Proj 1: 'Thiết kế lại website' (5 Tasks, 2 Comments)")
        print("   - Proj 2: 'Xây dựng ứng dụng Mobile' (2 Tasks)")
        print("   - Proj 3: 'Dự án Rỗng' (0 Tasks)")
        print("=" * 60)

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()