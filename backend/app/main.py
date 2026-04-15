from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import async_session, engine, Base
from app.api import auth, templates, testcases, plans, dashboard, ai, reports, export
from app.services.template_service import TemplateService


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_session() as db:
        await TemplateService.seed_builtin_templates(db)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(templates.router, prefix="/api/v1/templates", tags=["templates"])
app.include_router(testcases.router, prefix="/api/v1/testcases", tags=["testcases"])
app.include_router(plans.router, prefix="/api/v1/plans", tags=["plans"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["dashboard"])
app.include_router(ai.router, prefix="/api/v1", tags=["AI工具"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["reports"])
app.include_router(export.router, prefix="/api/v1/export", tags=["export"])


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    detail = "服务器内部错误，请稍后重试。"
    if settings.DEBUG:
        detail = f"{exc.__class__.__name__}: {exc}"
    return JSONResponse(
        status_code=500,
        content={
            "detail": detail,
            "path": str(request.url.path),
        },
    )


@app.get("/health")
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
