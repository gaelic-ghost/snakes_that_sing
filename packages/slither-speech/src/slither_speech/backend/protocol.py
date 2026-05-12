from typing import Protocol

from slither_speech.backend.jsonl import RequestSnapshot, ToolOperation, ToolRequestLine
from slither_speech.models.runtime import BackendReadiness


class BackendAdapter(Protocol):
    def readiness(self) -> BackendReadiness:
        """Return backend readiness without exposing transport details to routes."""
        ...

    def make_request(
        self,
        op: ToolOperation,
        fields: dict[str, object] | None = None,
        *,
        request_id: str | None = None,
    ) -> ToolRequestLine:
        """Create a JSONL request envelope for the backend worker."""
        ...

    def request_snapshot(self, request_id: str) -> RequestSnapshot | None:
        """Return retained events for one backend request."""
        ...

    def record_stdout_line(self, line: str) -> RequestSnapshot:
        """Parse and retain one JSONL event emitted by the backend worker."""
        ...
