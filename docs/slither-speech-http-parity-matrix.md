# SlitherSpeech HTTP Parity Matrix

This matrix tracks the first `SlitherSpeech` HTTP target against the current
`SpeakSwiftlyServer` route families and the `SpeakSwiftlyTool` JSONL operation
families.

Status values:

- `same`: keep the same path, method, input intent, and response intent.
- `adapted`: expose the same client capability with a documented Python or tool
  boundary difference.
- `deferred`: valid route, but implementation waits for a later milestone or
  missing tool support.
- `not applicable`: host lifecycle or Swift-only behavior that should not
  become a Python HTTP route.

## Runtime

| HTTP route | SpeakSwiftlyServer source | Tool operation | SlitherSpeech status | Notes |
| --- | --- | --- | --- | --- |
| `GET /healthz` | `HTTPRuntimeRoutes.swift` | process state plus optional `get_status` | `adapted` | Starts as FastAPI/process health; later includes tool health when the backend adapter exists. |
| `GET /readyz` | `HTTPRuntimeRoutes.swift` | process state plus optional `get_runtime_overview` | `adapted` | Starts degraded when `SLITHER_SPEECH_TOOL_PATH` is not configured. |
| `GET /overview` | `HTTPRuntimeRoutes.swift` | `get_runtime_overview` | `same` | Milestone 3 route. |
| `GET /status` | `HTTPRuntimeRoutes.swift` | `get_status` | `same` | Milestone 3 route. |
| `GET /configuration` | `HTTPRuntimeRoutes.swift` | runtime configuration reads | `adapted` | Tool coverage needs confirmation before exact response parity. |
| `PUT /configuration` | `HTTPRuntimeRoutes.swift` | `set_speech_backend` plus local config state | `adapted` | Startup-only settings may remain Python-local until the tool exposes matching persisted configuration behavior. |
| `POST /backend` | `HTTPRuntimeRoutes.swift` | `set_speech_backend` | `same` | Accepted-request style response. |
| `POST /models/reload` | `HTTPRuntimeRoutes.swift` | `reload_models` | `same` | Immediate runtime-control response. |
| `POST /models/unload` | `HTTPRuntimeRoutes.swift` | `unload_models` | `same` | Immediate runtime-control response. |

## Speech

| HTTP route | SpeakSwiftlyServer source | Tool operation | SlitherSpeech status | Notes |
| --- | --- | --- | --- | --- |
| `POST /speech/live` | `HTTPSpeechRoutes.swift` | `generate_speech` | `same` | Preserve accepted-request flow and retained event inspection. |
| `POST /speech/files` | `HTTPSpeechRoutes.swift` | `generate_audio_file` | `same` | Preserve retained artifact behavior. |
| `POST /speech/batches` | `HTTPSpeechRoutes.swift` | `generate_batch` | `same` | Preserve batch item request-context shaping where possible. |

## Voice Profiles

| HTTP route | SpeakSwiftlyServer source | Tool operation | SlitherSpeech status | Notes |
| --- | --- | --- | --- | --- |
| `GET /voices` | `HTTPVoiceRoutes.swift` | `list_voice_profiles` | `same` | Milestone 4 route. |
| `POST /voices/from-description` | `HTTPVoiceRoutes.swift` | `create_voice_profile_from_description` | `same` | Filesystem output path validation belongs in SlitherSpeech before sending JSONL. |
| `POST /voices/from-audio` | `HTTPVoiceRoutes.swift` | `create_voice_profile_from_audio` | `same` | Reference audio path validation belongs in SlitherSpeech before sending JSONL. |
| `PUT /voices/{profile_name}/name` | `HTTPVoiceRoutes.swift` | `update_voice_profile_name` | `same` | Accepted-request style response. |
| `POST /voices/{profile_name}/reroll` | `HTTPVoiceRoutes.swift` | `reroll_voice_profile` | `same` | Accepted-request style response. |
| `DELETE /voices/{profile_name}` | `HTTPVoiceRoutes.swift` | `delete_voice_profile` | `same` | Accepted-request style response. |

## Text Profiles

| HTTP route | SpeakSwiftlyServer source | Tool operation | SlitherSpeech status | Notes |
| --- | --- | --- | --- | --- |
| `GET /text-profiles` | `HTTPTextProfileRoutes.swift` | `list_text_profiles` | `same` | Milestone 4 route. |
| `GET /text-profiles/style` | `HTTPTextProfileRoutes.swift` | `get_active_text_profile_style` | `same` | Milestone 4 route. |
| `GET /text-profiles/base` | `HTTPTextProfileRoutes.swift` | text profile reads | `adapted` | Tool operation inventory needs exact base-profile read mapping. |
| `GET /text-profiles/active` | `HTTPTextProfileRoutes.swift` | `get_active_text_profile` | `same` | Milestone 4 route. |
| `GET /text-profiles/effective` | `HTTPTextProfileRoutes.swift` | `get_effective_text_profile` | `same` | Milestone 4 route. |
| `GET /text-profiles/effective/{profile_id}` | `HTTPTextProfileRoutes.swift` | `get_effective_text_profile` | `same` | Include `profile_id` in JSONL payload. |
| `GET /text-profiles/stored/{profile_id}` | `HTTPTextProfileRoutes.swift` | `get_text_profile` | `same` | Preserve not-found behavior. |
| `POST /text-profiles/stored` | `HTTPTextProfileRoutes.swift` | `create_text_profile` | `same` | Milestone 4 route. |
| `POST /text-profiles/load` | `HTTPTextProfileRoutes.swift` | `load_text_profiles` | `same` | Operator-triggered persistence refresh. |
| `POST /text-profiles/save` | `HTTPTextProfileRoutes.swift` | `save_text_profiles` | `same` | Operator-triggered persistence flush. |
| `PUT /text-profiles/style` | `HTTPTextProfileRoutes.swift` | `set_active_text_profile_style` | `same` | Milestone 4 route. |
| `PUT /text-profiles/stored/{profile_id}/name` | `HTTPTextProfileRoutes.swift` | `update_text_profile_name` | `same` | Milestone 4 route. |
| `PUT /text-profiles/active` | `HTTPTextProfileRoutes.swift` | `set_active_text_profile` | `same` | Milestone 4 route. |
| `POST /text-profiles/factory-reset` | `HTTPTextProfileRoutes.swift` | `factory_reset_text_profiles` | `same` | Milestone 4 route. |
| `POST /text-profiles/stored/{profile_id}/reset` | `HTTPTextProfileRoutes.swift` | `reset_text_profile` | `same` | Milestone 4 route. |
| `DELETE /text-profiles/stored/{profile_id}` | `HTTPTextProfileRoutes.swift` | `delete_text_profile` | `same` | Milestone 4 route. |
| `POST /text-profiles/replacements` | `HTTPTextProfileRoutes.swift` | `create_text_replacement` | `same` | Supports optional target stored profile. |
| `PUT /text-profiles/replacements/{replacement_id}` | `HTTPTextProfileRoutes.swift` | `replace_text_replacement` | `same` | Preserve route/body replacement id consistency check. |
| `DELETE /text-profiles/replacements/{replacement_id}` | `HTTPTextProfileRoutes.swift` | `delete_text_replacement` | `same` | Preserve optional `profile_id` query parameter. |

## Generation

| HTTP route | SpeakSwiftlyServer source | Tool operation | SlitherSpeech status | Notes |
| --- | --- | --- | --- | --- |
| `GET /generation/queue` | `HTTPGenerationRoutes.swift` | `list_generation_queue` | `same` | Milestone 4 route. |
| `DELETE /generation/queue` | `HTTPGenerationRoutes.swift` | `clear_generation_queue` | `same` | Milestone 4 route. |
| `GET /generation/jobs` | `HTTPGenerationRoutes.swift` | `list_generation_jobs` | `same` | Milestone 4 route. |
| `GET /generation/jobs/{job_id}` | `HTTPGenerationRoutes.swift` | `get_generation_job` | `same` | Milestone 4 route. |
| `DELETE /generation/jobs/{job_id}` | `HTTPGenerationRoutes.swift` | `expire_generation_job` | `same` | Milestone 4 route. |
| `GET /generation/artifacts` | `HTTPGenerationRoutes.swift` | `list_generated_files` | `same` | Milestone 4 route. |
| `GET /generation/artifacts/{artifact_id}` | `HTTPGenerationRoutes.swift` | `get_generated_file` | `same` | Milestone 4 route. |

## Playback

| HTTP route | SpeakSwiftlyServer source | Tool operation | SlitherSpeech status | Notes |
| --- | --- | --- | --- | --- |
| `GET /playback/state` | `HTTPPlaybackRoutes.swift` | `get_playback_state` | `same` | Milestone 4 route. |
| `GET /playback/queue` | `HTTPPlaybackRoutes.swift` | `list_playback_queue` | `same` | Milestone 4 route. |
| `POST /playback/pause` | `HTTPPlaybackRoutes.swift` | `playback_pause` | `same` | Immediate playback-control response. |
| `POST /playback/resume` | `HTTPPlaybackRoutes.swift` | `playback_resume` | `same` | Immediate playback-control response. |
| `DELETE /playback/queue` | `HTTPPlaybackRoutes.swift` | `clear_playback_queue` | `same` | Milestone 4 route. |

## Requests

| HTTP route | SpeakSwiftlyServer source | Tool operation | SlitherSpeech status | Notes |
| --- | --- | --- | --- | --- |
| `GET /requests` | `HTTPRequestRoutes.swift` | retained event store | `adapted` | SlitherSpeech owns retained request indexing from JSONL events. |
| `GET /requests/{request_id}` | `HTTPRequestRoutes.swift` | retained event store | `adapted` | SlitherSpeech reconstructs request detail from JSONL events unless the tool adds a direct request read. |
| `GET /requests/{request_id}/events` | `HTTPRequestRoutes.swift` | retained event store | `adapted` | Preserve SSE response shape where practical. |
| `DELETE /requests/{request_id}` | `HTTPRequestRoutes.swift` | `cancel_request`, `cancel_generation`, `cancel_playback` | `same` | Preserve optional `scope=generation|playback` query behavior. |

## Explicit Non-Parity

| Capability | Status | Notes |
| --- | --- | --- |
| Swift runtime startup and shutdown as client routes | `not applicable` | Owned by FastAPI process startup/shutdown and the backend adapter. |
| Raw Swift async streams | `not applicable` | Exposed as retained HTTP snapshots, SSE, and JSON responses instead. |
| `SpeakSwiftlyTool` line parser as a public HTTP concept | `not applicable` | JSONL remains an internal backend transport boundary. |
