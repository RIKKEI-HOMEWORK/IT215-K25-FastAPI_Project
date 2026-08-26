from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.db.database import init_db
from app.models import Project, ProjectMember, Task, TaskAttachment, TaskComment, User  # noqa: F401
from app.routers.auth import router as auth_router
from app.routers.projects import router as projects_router
from app.routers.tasks import project_tasks_router, tasks_router
from app.routers.users import router as users_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    summary="API quản lý dự án nhóm",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials="*" not in settings.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(projects_router)
app.include_router(project_tasks_router)
app.include_router(tasks_router)


@app.get("/", tags=["Hệ thống"], summary="Kiểm tra trạng thái hệ thống")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.PROJECT_NAME}
