from fastapi import APIRouter
from app.api.ai import upload, generate, providers

router = APIRouter(prefix="/ai", tags=["AI工具"])

router.include_router(upload.router)
router.include_router(generate.router)
router.include_router(providers.router)
