import os
from pathlib import Path

from slither_speech.models.runtime import BackendReadiness, BackendToolState
from slither_speech.settings import Settings


class SpeakSwiftlyToolBackend:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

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
