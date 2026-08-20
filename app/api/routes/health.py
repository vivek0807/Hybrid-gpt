from fastapi import APIRouter, Response, status

from app.core.config import get_settings
from app.core.memory_scanner import MemoryScanner

router = APIRouter(prefix="/health", tags=["health"])

settings = get_settings()


@router.get("")
def health():
    return {
        "status": "ok",
        "app": settings.app_name,
        "environment": settings.app_env
    }



@router.get("/readiness")
def readiness(response: Response) -> dict:
    scanner = MemoryScanner(settings)

    memory_path = scanner.get_memory_path()
    memory_files = scanner.scan()

    memory_ready = (
        not settings.memory_enabled
        or (
            memory_path.exists()
            and memory_path.is_dir()
        )
    )

    application_ready = memory_ready

    if not application_ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return {
        "status": "ready" if application_ready else "not_ready",
        "checks": {
            "memory": {
                "enabled": settings.memory_enabled,
                "ready": memory_ready,
                "path": str(memory_path),
                "files_found": len(memory_files),
            }
        },
    }


@router.get("/liveness")
def liveness():
    return {
        "status": "alive"
    }