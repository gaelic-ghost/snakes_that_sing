# SlitherSpeech Bootstrap Plan

This plan records the first implementation path for `SlitherSpeech`, the FastAPI
HTTP service in the `snakes_that_sing` uv Python workspace.

`SlitherSpeech` should expose an HTTP surface that matches `SpeakSwiftlyServer`
as closely as practical while using `SpeakSwiftlyTool` as the backend process.
The tool is treated as a newline-delimited JSON worker, not as a conventional
subcommand CLI. A help command is not required for the first integration slice.

## Source Truth

- `SpeakSwiftlyServer` is the HTTP parity source.
- `SpeakSwiftlyTool` is the backend execution source.
- `SpeakSwiftly` is the typed runtime behavior source.
- `SlitherSpeech` is a Python transport adapter over the tool contract.

The most important upstream source files and docs are:

- `SpeakSwiftlyServer/Sources/SpeakSwiftlyServer/HTTP/`
- `SpeakSwiftlyServer/docs/maintainers/speakswiftly-api-coverage-matrix.md`
- `SpeakSwiftly/Sources/SpeakSwiftlyTool/SpeakSwiftlyTool.swift`
- `SpeakSwiftly/Sources/SpeakSwiftlyTool/ToolRequest.swift`
- `SpeakSwiftly/Sources/SpeakSwiftlyTool/ToolRequest+RawRequests.swift`
- `SpeakSwiftly/Sources/SpeakSwiftlyTool/ToolJSONLOutput.swift`
- `SpeakSwiftly/docs/maintainers/speakswiftly-tool-api-adapter-plan-2026-05-06.md`

## Product Goal

Build a Python/FastAPI version of the SpeakSwiftly HTTP server that can run
locally, speak the same broad HTTP language as `SpeakSwiftlyServer`, and delegate
actual speech runtime work to `SpeakSwiftlyTool`.

The early value is not replacing `SpeakSwiftlyServer`. The early value is a
Python service host that can:

- prove the JSONL tool boundary is sufficient for non-Swift consumers
- make HTTP transport behavior easier to inspect from Python
- provide a future home for Python-native service experiments
- keep parity pressure visible through tests and a maintained route matrix

## Non-Goals For The First Pass

- Do not implement a Python TTS engine.
- Do not bypass `SpeakSwiftlyTool` to call Swift internals directly.
- Do not add MCP in the first slice unless the HTTP surface needs shared code
  that makes a later MCP surface obvious.
- Do not preserve legacy compatibility shims that are not part of the current
  `SpeakSwiftlyServer` or `SpeakSwiftlyTool` contracts.
- Do not depend on machine-local package paths in committed Python metadata.

## Workspace Shape

Root project:

```text
snakes_that_sing/
  pyproject.toml
  uv.lock
  .python-version
  README.md
  ROADMAP.md
  docs/
    slither-speech-bootstrap-plan.md
  packages/
    slither-speech/
    pyproject.toml
    src/slither_speech/
    tests/
```

The first member should be the FastAPI service project:

- distribution name: `slither-speech`
- import package: `slither_speech`
- service name: `SlitherSpeech`
- default Python: `3.13`
- package manager and runner: `uv`

Do not add a shared Python package until a second service or library member has
a concrete need for shared code.

## Bootstrap Commands

Use the repo's Python skill scaffolding as the preferred path when available:

```bash
scripts/init_python_service.sh \
  --name snakes-that-sing \
  --mode workspace \
  --path . \
  --members "slither-speech" \
  --profile-map "slither-speech=service" \
  --python 3.13 \
  --force
```

If the scaffold script is not available in the checkout, use uv directly and
then add the same project conventions by hand:

```bash
uv init --app --name slither-speech --python 3.13 --vcs none packages/slither-speech
uv add --package slither-speech "fastapi[standard]" pydantic-settings python-dotenv
uv add --package slither-speech --group dev pytest ruff mypy
```

The service should run locally with:

```bash
uv run --package slither-speech fastapi dev src/slither_speech/app.py
uv run --package slither-speech fastapi run src/slither_speech/app.py
```

## Initial Service Layout

```text
packages/slither-speech/src/slither_speech/
  app.py
  settings.py
  routes/
    runtime.py
    speech.py
    voices.py
    text_profiles.py
    generation.py
    playback.py
    requests.py
  backend/
    speak_swiftly_tool.py
    jsonl.py
    models.py
    errors.py
  models/
    runtime.py
    speech.py
    voices.py
    text_profiles.py
    generation.py
    playback.py
    requests.py
```

The route modules should stay thin. Their job is HTTP input/output, status
codes, and request model validation. Backend execution belongs in
`backend/speak_swiftly_tool.py`, and JSONL envelope translation belongs in
`backend/jsonl.py`.

## Configuration

Use `pydantic-settings` for typed configuration. Commit safe defaults in `.env`
and ignore `.env.local` for local overrides.

Initial settings:

- `SLITHER_SPEECH_HOST`
- `SLITHER_SPEECH_PORT`
- `SLITHER_SPEECH_TOOL_PATH`
- `SLITHER_SPEECH_STATE_ROOT`
- `SLITHER_SPEECH_SYSTEM_PROFILE_RESOURCE_ROOT`
- `SLITHER_SPEECH_ALLOW_PROFILE_CPU_FALLBACK`
- `SLITHER_SPEECH_MARVIS_RESIDENT_POLICY`
- `SLITHER_SPEECH_REQUEST_TIMEOUT_SECONDS`
- `SLITHER_SPEECH_STARTUP_PROBE_TIMEOUT_SECONDS`

The operator-facing configuration error for a missing tool must name the setting
and explain that `SpeakSwiftlyTool` is the executable backend required by
SlitherSpeech.

## Tool Backend Contract

`SpeakSwiftlyTool` currently starts the runtime, reads one JSON object per line
from stdin, writes JSONL events to stdout, and writes structured logs or startup
errors to stderr.

Known launch options:

- `--state-root PATH`
- `--system-profile-resource-root PATH`
- `--allow-profile-cpu-fallback`
- `--marvis-resident-policy dual_resident_serialized|single_resident_dynamic`

The Python backend adapter should:

- launch one long-lived `SpeakSwiftlyTool` process per FastAPI application
- send JSONL requests with stable request IDs
- read stdout JSONL events continuously
- retain request snapshots and event history for HTTP inspection
- surface stderr startup failures as explicit health and startup errors
- shut down the process cleanly during FastAPI shutdown
- keep route handlers away from direct subprocess calls

If a later tool release adds a help command, SlitherSpeech can use it for a
startup diagnostic, but the first implementation should inspect behavior through
the current JSONL worker contract.

## HTTP Parity Target

Start from the current `SpeakSwiftlyServer` HTTP families:

- `GET /healthz`
- `GET /readyz`
- `GET /overview`
- `GET /status`
- `GET /configuration`
- `PUT /configuration`
- `POST /backend`
- `POST /models/reload`
- `POST /models/unload`
- `POST /speech/live`
- `POST /speech/files`
- `POST /speech/batches`
- `GET /voices`
- voice profile create, clone, rename, reroll, and delete routes
- text profile style, active profile, stored profile, replacement, load, save,
  reset, and factory-reset routes
- `GET /generation/queue`
- generation job and artifact read routes
- `GET /playback/queue`
- `GET /playback/state`
- `POST /playback/pause`
- `POST /playback/resume`
- `DELETE /playback/queue`
- retained request listing, detail, event, cancellation, and scoped cancellation
  routes

Each route should be classified in a parity matrix before implementation:

- `same`: same path, method, input, and response intent
- `adapted`: same client capability with a documented Python/tool-specific
  response or behavior difference
- `deferred`: valid route, but blocked by missing tool support or a deliberate
  later milestone
- `not applicable`: host lifecycle or Swift-only behavior that should not be
  exposed by SlitherSpeech

## Implementation Slices

### Slice 0: Workspace Foundation

Create the uv workspace, service member, settings baseline, lint/test/typecheck
tooling, and a placeholder FastAPI app.

Validation:

```bash
uv run --package slither-speech pytest
uv run --package slither-speech ruff check .
uv run --package slither-speech mypy .
```

### Slice 1: Source Parity Matrix

Create a maintained route matrix under `docs/` that maps
`SpeakSwiftlyServer` HTTP routes to `SpeakSwiftlyTool` JSONL operations.

Expected output:

- route path and method
- request model source
- response model source
- JSONL operation name
- parity classification
- notes for intentional differences

### Slice 2: Tool Process Adapter

Implement the long-lived subprocess owner, JSONL writer, JSONL reader, event
store, timeout handling, and startup/shutdown hooks.

The first tests should use a fake tool process or fake backend object so route
tests do not require model downloads or audio generation.

### Slice 3: Runtime And Health Routes

Implement the lowest-risk read/control routes first:

- health
- readiness
- overview
- status
- configuration read
- model reload/unload
- backend switch

This slice proves startup, request IDs, JSONL round trips, retained events, and
human-readable operator failures.

### Slice 4: Speech Submission Routes

Implement live speech, file speech, and batch speech routes.

The HTTP behavior should preserve `SpeakSwiftlyServer` accepted-request style:
the HTTP response confirms acceptance and request identity, while request detail
and event routes expose progress and completion.

### Slice 5: Voice And Text Profile Routes

Implement voice profile and text profile families after the accepted-request
flow is stable.

Pay special attention to filesystem-facing inputs:

- voice clone reference audio paths
- voice design output paths
- profile resource roots
- text profile persistence paths

These need explicit validation and readable errors because they cross the HTTP
to local-filesystem boundary.

### Slice 6: Generation, Playback, And Requests

Implement retained generation jobs, artifacts, playback queue/state, playback
controls, retained request reads, request events, and cancellation.

This slice closes most parity gaps and should add contract tests that compare
the Python response shape against saved `SpeakSwiftlyServer` fixtures where
practical.

### Slice 7: Local E2E And Operator Docs

Add a small local E2E lane that can run with a real `SpeakSwiftlyTool` artifact
when the artifact path is configured.

Document:

- installing or pointing at `SpeakSwiftlyTool`
- starting SlitherSpeech
- probing health and readiness
- submitting a short speech request
- inspecting retained request events
- stopping the service

## Validation Strategy

Use three validation lanes:

- unit tests with fake backend responses
- HTTP tests through FastAPI's test client
- optional local E2E tests against a real `SpeakSwiftlyTool`

Baseline commands:

```bash
uv run --package slither-speech pytest
uv run --package slither-speech ruff check .
uv run --package slither-speech mypy .
```

The real-tool E2E lane should be opt-in and skipped unless
`SLITHER_SPEECH_TOOL_PATH` points at an executable artifact.

## Design Rules

- Keep data flow straight: HTTP route, typed request model, backend adapter,
  JSONL operation, retained response/event model.
- Keep subprocess ownership in one module.
- Keep route modules organized by HTTP capability family.
- Keep generated or captured parity fixtures small and readable.
- Prefer explicit `adapted` route notes over pretending Python behavior is
  byte-for-byte identical when the tool boundary changes the mechanics.
- Keep every operator-facing error message concrete enough to identify the
  setting, route, backend request, or tool process that failed.

## Open Questions

- Should `SlitherSpeech` eventually expose FastMCP beside HTTP, or should MCP
  stay owned by `SpeakSwiftlyServer` until Python HTTP parity is real?
- Should the Python service launch exactly one shared tool process, or should a
  later mode support a process pool for isolated long-running jobs?
- Which `SpeakSwiftlyTool` artifact path should become the default for local
  development once the workspace is bootstrapped?
- Should the parity fixture source be checked-in JSON captured from
  `SpeakSwiftlyServer`, generated from route/model source, or both?
