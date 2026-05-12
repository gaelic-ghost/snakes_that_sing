from typing import Annotated

from fastapi import Depends, FastAPI

from slither_speech.settings import Settings, get_settings


def create_app() -> FastAPI:
    app = FastAPI(
        title="SlitherSpeech",
        summary="FastAPI HTTP adapter for SpeakSwiftlyTool.",
        version="0.1.0",
    )

    @app.get("/healthz")
    async def healthz(settings: Annotated[Settings, Depends(get_settings)]) -> dict[str, str]:
        return {
            "status": "ok",
            "service": settings.app_name,
            "environment": settings.environment,
        }

    @app.get("/readyz")
    async def readyz(settings: Annotated[Settings, Depends(get_settings)]) -> dict[str, str]:
        tool_status = "configured" if settings.tool_path else "not_configured"
        return {
            "status": "degraded" if tool_status == "not_configured" else "ready",
            "service": settings.app_name,
            "tool": tool_status,
        }

    return app


app = create_app()
