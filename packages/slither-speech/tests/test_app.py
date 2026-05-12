from fastapi.testclient import TestClient

from slither_speech.app import app
from slither_speech.settings import get_settings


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
    assert response.json()["tool"] == "not_configured"
