from app.routers.auth import router as auth_router
from app.routers.projects import router as projects_router
from app.routers.tasks import project_tasks_router, tasks_router
from app.routers.users import router as users_router

__all__ = ["auth_router", "users_router", "projects_router", "project_tasks_router", "tasks_router"]
