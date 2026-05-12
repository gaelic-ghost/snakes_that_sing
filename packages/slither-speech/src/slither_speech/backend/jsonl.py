from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Literal
from uuid import uuid4

type JsonObject = dict[str, Any]
type ToolOperation = Literal[
    "generate_speech",
    "generate_audio_file",
    "generate_batch",
    "get_generated_file",
    "list_generated_files",
    "get_generated_batch",
    "list_generated_batches",
    "expire_generation_job",
    "get_generation_job",
    "list_generation_jobs",
    "create_voice_profile_from_description",
    "upsert_system_voice_profile_from_description",
    "create_voice_profile_from_audio",
    "list_voice_profiles",
    "update_voice_profile_name",
    "reroll_voice_profile",
    "delete_voice_profile",
    "get_active_text_profile",
    "get_text_profile",
    "list_text_profiles",
    "get_active_text_profile_style",
    "list_text_profile_styles",
    "get_effective_text_profile",
    "get_text_profile_persistence",
    "load_text_profiles",
    "save_text_profiles",
    "set_active_text_profile_style",
    "create_text_profile",
    "update_text_profile_name",
    "set_active_text_profile",
    "delete_text_profile",
    "factory_reset_text_profiles",
    "reset_text_profile",
    "create_text_replacement",
    "replace_text_replacement",
    "delete_text_replacement",
    "list_generation_queue",
    "list_playback_queue",
    "get_status",
    "get_runtime_overview",
    "get_default_voice_profile",
    "set_default_voice_profile",
    "set_speech_backend",
    "reload_models",
    "unload_models",
    "playback_pause",
    "playback_resume",
    "get_playback_state",
    "clear_queue",
    "clear_generation_queue",
    "clear_playback_queue",
    "cancel_request",
    "cancel_generation",
    "cancel_playback",
]


@dataclass(frozen=True)
class ToolRequestLine:
    id: str
    op: ToolOperation
    fields: Mapping[str, Any] = field(default_factory=dict)

    @classmethod
    def create(
        cls,
        op: ToolOperation,
        fields: Mapping[str, Any] | None = None,
        *,
        request_id: str | None = None,
    ) -> ToolRequestLine:
        return cls(id=request_id or f"slither-{uuid4()}", op=op, fields=fields or {})

    def to_object(self) -> JsonObject:
        return _drop_none({"id": self.id, "op": self.op, **dict(self.fields)})

    def to_json_line(self) -> str:
        return json.dumps(self.to_object(), separators=(",", ":"), sort_keys=True) + "\n"


@dataclass(frozen=True)
class ToolEvent:
    id: str
    payload: JsonObject

    @classmethod
    def parse_line(cls, line: str) -> ToolEvent:
        try:
            payload = json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError(
                "SpeakSwiftlyTool stdout produced a line that is not valid JSON. "
                f"Line prefix: {line[:80]!r}"
            ) from error

        if not isinstance(payload, dict):
            raise ValueError(
                "SpeakSwiftlyTool stdout produced a JSONL event that is not an object. "
                f"Decoded type: {type(payload).__name__}."
            )

        request_id = payload.get("id")
        if not isinstance(request_id, str) or not request_id.strip():
            raise ValueError(
                "SpeakSwiftlyTool stdout produced a JSONL event without a non-empty string 'id'."
            )

        return cls(id=request_id, payload=payload)


@dataclass(frozen=True)
class RequestSnapshot:
    id: str
    events: tuple[ToolEvent, ...]

    @property
    def latest(self) -> ToolEvent | None:
        return self.events[-1] if self.events else None


class RequestEventStore:
    def __init__(self) -> None:
        self._events: defaultdict[str, list[ToolEvent]] = defaultdict(list)

    def record(self, event: ToolEvent) -> RequestSnapshot:
        events = self._events[event.id]
        events.append(event)
        return RequestSnapshot(id=event.id, events=tuple(events))

    def get(self, request_id: str) -> RequestSnapshot | None:
        events = self._events.get(request_id)
        if events is None:
            return None
        return RequestSnapshot(id=request_id, events=tuple(events))

    def list(self) -> tuple[RequestSnapshot, ...]:
        return tuple(
            RequestSnapshot(id=request_id, events=tuple(events))
            for request_id, events in self._events.items()
        )


def _drop_none(value: JsonObject) -> JsonObject:
    return {
        key: nested
        for key, item in value.items()
        if (nested := _drop_none_nested(item)) is not None
    }


def _drop_none_nested(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, dict):
        return _drop_none(value)
    if isinstance(value, list):
        return [_drop_none_nested(item) for item in value]
    return value
