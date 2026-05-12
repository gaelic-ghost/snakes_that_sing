from typing import Literal

from pydantic import BaseModel


BackendToolState = Literal["configured", "missing", "not_configured", "not_executable"]
ReadinessState = Literal["degraded", "ready"]


class BackendReadiness(BaseModel):
    tool: BackendToolState
    tool_path: str | None = None
    message: str | None = None

    @property
    def status(self) -> ReadinessState:
        return "ready" if self.tool == "configured" else "degraded"


class HealthResponse(BaseModel):
    status: Literal["ok"]
    service: str
    environment: str


class ReadinessResponse(BaseModel):
    status: ReadinessState
    service: str
    tool: BackendToolState
    tool_path: str | None = None
    message: str | None = None
