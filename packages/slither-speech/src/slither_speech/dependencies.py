from typing import Annotated

from fastapi import Depends

from slither_speech.backend.protocol import BackendAdapter
from slither_speech.backend.speak_swiftly_tool import SpeakSwiftlyToolBackend
from slither_speech.settings import Settings, get_settings


def get_backend(settings: Annotated[Settings, Depends(get_settings)]) -> BackendAdapter:
    return SpeakSwiftlyToolBackend(settings)
