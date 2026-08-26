from enum import Enum


class UserRole(str, Enum):
    """Vai trò người dùng trên hệ thống."""

    USER = "USER"
    ADMIN = "ADMIN"


class ProjectMemberRole(str, Enum):
    """Vai trò thành viên trong một dự án."""

    OWNER = "OWNER"
    MEMBER = "MEMBER"


class TaskStatus(str, Enum):
    """Trạng thái công việc."""

    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class TaskPriority(str, Enum):
    """Mức ưu tiên của công việc."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"