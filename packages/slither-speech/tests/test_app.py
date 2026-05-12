from collections.abc import Iterator
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from slither_speech.app import app
from slither_speech.backend.jsonl import RequestEventStore, ToolEvent, ToolRequestLine
from slither_speech.backend.speak_swiftly_tool import SpeakSwiftlyToolBackend
from slither_speech.dependencies import get_backend
from slither_speech.models.runtime import BackendReadiness
from slither_speech.settings import Settings, get_settings


class FakeReadyBackend:
    def readiness(self) -> BackendReadiness:
        return BackendReadiness(tool="configured")


@pytest.fixture(autouse=True)
def clear_dependency_overrides(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.delenv("SLITHER_SPEECH_TOOL_PATH", raising=False)
    get_settings.cache_clear()
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()
    get_settings.cache_clear()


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


def test_speak_swiftly_tool_backend_reports_non_executable_tool_path(tmp_path: Path) -> None:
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


def test_speak_swiftly_tool_backend_builds_launch_arguments(tmp_path: Path) -> None:
    tool_path = tmp_path / "SpeakSwiftlyTool"
    state_root = tmp_path / "state"
    profile_root = tmp_path / "profiles"
    tool_path.write_text("#!/bin/sh\n", encoding="utf-8")
    tool_path.chmod(0o755)
    backend = SpeakSwiftlyToolBackend(
        Settings(
            tool_path=tool_path,
            state_root=state_root,
            system_profile_resource_root=profile_root,
            allow_profile_cpu_fallback=True,
            marvis_resident_policy="dual_resident_serialized",
        )
    )

    assert backend.launch_arguments() == [
        str(tool_path),
        "--state-root",
        str(state_root),
        "--system-profile-resource-root",
        str(profile_root),
        "--allow-profile-cpu-fallback",
        "--marvis-resident-policy",
        "dual_resident_serialized",
    ]


def test_speak_swiftly_tool_backend_records_stdout_events() -> None:
    backend = SpeakSwiftlyToolBackend(Settings())

    snapshot = backend.record_stdout_line(
        '{"event":"started","id":"request-1","op":"get_runtime_overview"}'
    )

    assert snapshot.id == "request-1"
    assert snapshot.latest is not None
    assert snapshot.latest.payload["event"] == "started"
    assert backend.request_snapshot("request-1") == snapshot


def test_tool_request_line_serializes_flattened_jsonl() -> None:
    request = ToolRequestLine.create(
        "get_status",
        {"text_profile_id": None, "request_context": {"cwd": "/tmp/example", "repo_root": None}},
        request_id="status-1",
    )

    assert request.to_json_line() == (
        '{"id":"status-1","op":"get_status","request_context":{"cwd":"/tmp/example"}}\n'
    )


def test_tool_event_store_retains_events_by_request_id() -> None:
    store = RequestEventStore()

    first = store.record(
        ToolEvent.parse_line('{"event":"started","id":"request-1","op":"get_status"}')
    )
    second = store.record(
        ToolEvent.parse_line('{"id":"request-1","ok":true,"status":{"stage":"ready"}}')
    )

    assert first.latest is not None
    assert first.latest.payload["event"] == "started"
    assert second.latest is not None
    assert second.latest.payload["ok"] is True
    assert store.get("request-1") == second
    assert [snapshot.id for snapshot in store.list()] == ["request-1"]


def test_tool_event_rejects_stdout_line_without_request_id() -> None:
    with pytest.raises(ValueError, match="non-empty string 'id'"):
        ToolEvent.parse_line('{"event":"worker_status"}')
