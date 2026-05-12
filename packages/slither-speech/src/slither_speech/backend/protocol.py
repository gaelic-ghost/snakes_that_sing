from typing import Protocol

from slither_speech.models.runtime import BackendReadiness


class BackendAdapter(Protocol):
    def readiness(self) -> BackendReadiness:
        """Return backend readiness without exposing transport details to routes."""
        ...
