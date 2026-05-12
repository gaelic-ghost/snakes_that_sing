from collections.abc import Iterator

from fastapi.testclient import TestClient
import pytest

from slither_speech.app import app
from slither_speech.backend.speak_swiftly_tool import SpeakSwiftlyToolBackend
from slither_speech.dependencies import get_backend
from slither_speech.models.runtime import BackendReadiness
from slither_speech.settings import Settings, get_settings


class FakeReadyBackend:
    def readiness(self) -> BackendReadiness:
        return BackendReadiness(tool="configured")


@pytest.fixture(autouse=True)
def clear_dependency_overrides() -> Iterator[None]:
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()


def test_settings_load_defaults() -> None:
    settings = get_settings()

    assert settings.app_name == "SlitherSpeech"
    assert settings.host == "127.0.0.1"
    assert settings.port == 7338


def test_healthz_reports_ok() -> None:
    client = TestClient(app)

    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readyz_reports_missing_tool_as_degraded() -> None:
    client = TestClient(app)

    response = client.get("/readyz")

    assert response.status_code == 200
    assert response.json() == {
        "status": "degraded",
        "service": "SlitherSpeech",
        "tool": "not_configured",
        "tool_path": None,
        "message": (
            "SLITHER_SPEECH_TOOL_PATH is not configured. "
            "SlitherSpeech requires the SpeakSwiftlyTool executable backend "
            "before speech runtime routes can become ready."
        ),
    }


def test_readyz_uses_backend_adapter_dependency() -> None:
    app.dependency_overrides[get_backend] = FakeReadyBackend
    client = TestClient(app)

    response = client.get("/readyz")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "service": "SlitherSpeech",
        "tool": "configured",
        "tool_path": None,
        "message": None,
    }


def test_speak_swiftly_tool_backend_reports_non_executable_tool_path(tmp_path) -> None:
    tool_path = tmp_path / "SpeakSwiftlyTool"
    tool_path.write_text("#!/bin/sh\n", encoding="utf-8")
    tool_path.chmod(0o644)
    backend = SpeakSwiftlyToolBackend(Settings(tool_path=tool_path))

    readiness = backend.readiness()

    assert readiness.status == "degraded"
    assert readiness.tool == "not_executable"
    assert readiness.tool_path == str(tool_path)
    assert readiness.message is not None
    assert "SLITHER_SPEECH_TOOL_PATH" in readiness.message
