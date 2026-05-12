import os
from pathlib import Path

from slither_speech.backend.jsonl import (
    RequestEventStore,
    RequestSnapshot,
    ToolEvent,
    ToolOperation,
    ToolRequestLine,
)
from slither_speech.models.runtime import BackendReadiness, BackendToolState
from slither_speech.settings import Settings


class SpeakSwiftlyToolBackend:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._event_store = RequestEventStore()

    def readiness(self) -> BackendReadiness:
        tool_path = self._settings.tool_path
        if tool_path is None:
            return BackendReadiness(
                tool="not_configured",
                message=(
                    "SLITHER_SPEECH_TOOL_PATH is not configured. "
                    "SlitherSpeech requires the SpeakSwiftlyTool executable backend "
                    "before speech runtime routes can become ready."
                ),
            )

        if not tool_path.exists():
            return self._unavailable_tool(
                tool_path=tool_path,
                tool="missing",
                message=(
                    "SLITHER_SPEECH_TOOL_PATH points to a path that does not exist. "
                    "Set it to the SpeakSwiftlyTool executable built for local use."
                ),
            )

        if not tool_path.is_file():
            return self._unavailable_tool(
                tool_path=tool_path,
                tool="not_executable",
                message=(
                    "SLITHER_SPEECH_TOOL_PATH points to a non-file path. "
                    "Set it to the SpeakSwiftlyTool executable, not a directory."
                ),
            )

        if not os.access(tool_path, os.X_OK):
            return self._unavailable_tool(
                tool_path=tool_path,
                tool="not_executable",
                message=(
                    "SLITHER_SPEECH_TOOL_PATH points to a file that is not executable. "
                    "Build SpeakSwiftlyTool and ensure the artifact can be executed by "
                    "the SlitherSpeech process."
                ),
            )

        return BackendReadiness(tool="configured")

    def make_request(
        self,
        op: ToolOperation,
        fields: dict[str, object] | None = None,
        *,
        request_id: str | None = None,
    ) -> ToolRequestLine:
        return ToolRequestLine.create(op=op, fields=fields, request_id=request_id)

    def request_snapshot(self, request_id: str) -> RequestSnapshot | None:
        return self._event_store.get(request_id)

    def record_stdout_line(self, line: str) -> RequestSnapshot:
        return self._event_store.record(ToolEvent.parse_line(line))

    def launch_arguments(self) -> list[str]:
        readiness = self.readiness()
        if readiness.tool != "configured" or self._settings.tool_path is None:
            message = readiness.message or (
                "SpeakSwiftlyTool launch arguments are unavailable because "
                "SLITHER_SPEECH_TOOL_PATH is not configured with an executable file."
            )
            raise RuntimeError(message)

        arguments = [str(self._settings.tool_path)]
        if self._settings.state_root is not None:
            arguments.extend(["--state-root", str(self._settings.state_root)])
        if self._settings.system_profile_resource_root is not None:
            arguments.extend(
                [
                    "--system-profile-resource-root",
                    str(self._settings.system_profile_resource_root),
                ]
            )
        if self._settings.allow_profile_cpu_fallback:
            arguments.append("--allow-profile-cpu-fallback")
        arguments.extend(["--marvis-resident-policy", self._settings.marvis_resident_policy])
        return arguments

    def _unavailable_tool(
        self,
        *,
        tool_path: Path,
        tool: BackendToolState,
        message: str,
    ) -> BackendReadiness:
        return BackendReadiness(
            tool=tool,
            tool_path=str(tool_path),
            message=message,
        )
