from typing import Annotated

from fastapi import APIRouter, Depends

from slither_speech.backend.protocol import BackendAdapter
from slither_speech.dependencies import get_backend
from slither_speech.models.runtime import HealthResponse, ReadinessResponse
from slither_speech.settings import Settings, get_settings

router = APIRouter(tags=["runtime"])


@router.get("/healthz", response_model=HealthResponse)
async def healthz(settings: Annotated[Settings, Depends(get_settings)]) -> HealthResponse:
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        environment=settings.environment,
    )


@router.get("/readyz", response_model=ReadinessResponse)
async def readyz(
    settings: Annotated[Settings, Depends(get_settings)],
    backend: Annotated[BackendAdapter, Depends(get_backend)],
) -> ReadinessResponse:
    backend_readiness = backend.readiness()
    return ReadinessResponse(
        status=backend_readiness.status,
        service=settings.app_name,
        tool=backend_readiness.tool,
        tool_path=backend_readiness.tool_path,
        message=backend_readiness.message,
    )
