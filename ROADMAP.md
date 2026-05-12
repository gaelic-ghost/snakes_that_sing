# Snakes That Sing Roadmap

Use this roadmap to track milestone-level delivery through checklist sections.

## Table of Contents

- [Vision](#vision)
- [Product Principles](#product-principles)
- [Milestone Progress](#milestone-progress)
- [Milestone 0: Workspace Foundation](#milestone-0-workspace-foundation)
- [Milestone 1: HTTP Parity Map](#milestone-1-http-parity-map)
- [Milestone 2: SpeakSwiftlyTool Backend Adapter](#milestone-2-speakswiftlytool-backend-adapter)
- [Milestone 3: Runtime And Speech Routes](#milestone-3-runtime-and-speech-routes)
- [Milestone 4: Profiles, Playback, And Retained Requests](#milestone-4-profiles-playback-and-retained-requests)
- [Milestone 5: Local E2E And Operator Docs](#milestone-5-local-e2e-and-operator-docs)
- [Backlog Candidates](#backlog-candidates)
- [History](#history)

## Vision

- Build `snakes_that_sing` into a uv-managed Python workspace for Python service
  experiments around Gale's TTS systems.
- Ship `SlitherSpeech` as the first workspace member: a FastAPI HTTP server that
  mirrors the current `SpeakSwiftlyServer` HTTP surface as closely as practical
  while delegating runtime work to the JSONL `SpeakSwiftlyTool` executable.
- Keep the Python service useful as a transport adapter and inspection surface,
  not a fork of the Swift runtime or a separate TTS engine.

## Product Principles

- Preserve `SpeakSwiftlyServer` as the HTTP parity source until the roadmap
  explicitly records an intentional Python-specific deviation.
- Treat `SpeakSwiftlyTool` as a long-lived JSONL worker backend, not as a
  conventional help/subcommand CLI.
- Keep uv as the only Python package, run, and validation surface.
- Keep route code thin: FastAPI owns HTTP shape, the backend adapter owns
  subprocess and JSONL behavior, and typed models own validation.
- Make every operator-facing failure readable, concrete, and tied to a setting,
  route, backend request, or tool-process condition.
- Avoid committed machine-local dependency paths; local tool artifact paths
  belong in `.env.local` or another ignored local override.

## Milestone Progress

Use this section as a concise rollup of milestone names and statuses, not as a second task list.

- Milestone 0: Workspace Foundation - Completed
- Milestone 1: HTTP Parity Map - Completed
- Milestone 2: SpeakSwiftlyTool Backend Adapter - In Progress
- Milestone 3: Runtime And Speech Routes - Planned
- Milestone 4: Profiles, Playback, And Retained Requests - Planned
- Milestone 5: Local E2E And Operator Docs - Planned

## Milestone 0: Workspace Foundation

### Status

Completed

### Scope

- [x] Bootstrap the repository as a uv Python workspace with `SlitherSpeech` as
  the first FastAPI service member.
- [x] Establish Python tooling, settings, local environment files, README
  direction, and initial service shape without implementing transport parity yet.

### Tickets

- [x] Initialize the uv workspace at the repository root.
- [x] Create the `slither-speech` service member with import package
  `slither_speech`.
- [x] Add FastAPI, pydantic-settings, python-dotenv, pytest, ruff, and mypy.
- [x] Add committed safe `.env` defaults and ignored `.env.local` overrides.
- [x] Add typed settings for host, port, tool path, state root, system profile
  resource root, CPU fallback, Marvis resident policy, and timeouts.
- [x] Create the initial FastAPI app entry point and placeholder route modules.
- [x] Add the initial `uv run --package slither-speech` validation commands.

### Exit Criteria

- [x] `uv run --package slither-speech pytest` passes.
- [x] `uv run --package slither-speech ruff check .` passes.
- [x] `uv run --package slither-speech mypy .` passes.
- [x] The development server can start with `fastapi dev`.

## Milestone 1: HTTP Parity Map

### Status

Completed

### Scope

- [x] Build a durable route matrix that compares `SpeakSwiftlyServer` HTTP
  routes to `SpeakSwiftlyTool` JSONL operations before route implementation
  starts.

### Tickets

- [x] Inventory current `SpeakSwiftlyServer` HTTP routes from the runtime,
  speech, voice, text profile, generation, playback, and request route files.
- [x] Inventory current `SpeakSwiftlyTool` JSONL operations from the raw request
  and tool request sources.
- [x] Create a docs route matrix with path, method, request model, response
  model, JSONL operation, parity status, and notes.
- [x] Classify each route as `same`, `adapted`, `deferred`, or `not applicable`.
- [x] Record the first set of intentional Python/tool-boundary deviations.

### Exit Criteria

- [x] Every current `SpeakSwiftlyServer` HTTP route family is represented in the
  route matrix.
- [x] Every route intended for `SlitherSpeech` has an implementation milestone.
- [x] Every deferred or adapted route has a concrete reason.

## Milestone 2: SpeakSwiftlyTool Backend Adapter

### Status

In Progress

### Scope

- [ ] Implement the process owner that lets FastAPI use `SpeakSwiftlyTool` as a
  long-lived backend worker through stdin/stdout JSONL.

### Tickets

- [ ] Add a backend module that launches `SpeakSwiftlyTool` with configured
  launch options.
- [ ] Add a JSONL request writer with stable request IDs.
- [ ] Add a stdout event reader that retains per-request event history.
- [ ] Add stderr capture for startup and runtime diagnostics.
- [ ] Add timeout handling for accepted requests and synchronous control reads.
- [ ] Add FastAPI startup and shutdown integration for the backend process.
- [ ] Add fake-backend tests so HTTP route tests do not require real model
  downloads or audio generation.

### Exit Criteria

- [ ] The app can start with a fake backend.
- [ ] The app reports a readable configuration error when the tool path is
  missing or not executable.
- [ ] Unit tests cover JSONL request sending, event retention, timeout behavior,
  stderr diagnostics, and shutdown cleanup.

## Milestone 3: Runtime And Speech Routes

### Status

Planned

### Scope

- [ ] Implement the first useful HTTP surface: runtime health, readiness,
  overview/status/configuration controls, model controls, backend switching, and
  speech submission routes.

### Tickets

- [ ] Implement `GET /healthz` and `GET /readyz`.
- [ ] Implement `GET /overview` and `GET /status`.
- [ ] Implement `GET /configuration` and `PUT /configuration` where the tool
  contract supports the behavior.
- [ ] Implement `POST /backend`, `POST /models/reload`, and
  `POST /models/unload`.
- [ ] Implement `POST /speech/live`, `POST /speech/files`, and
  `POST /speech/batches`.
- [ ] Preserve accepted-request style responses for long-running operations.
- [ ] Add HTTP tests for success, validation failure, backend failure, and
  timeout behavior.

### Exit Criteria

- [ ] Runtime and speech route tests pass against the fake backend.
- [ ] Accepted speech requests can be inspected through retained request state.
- [ ] Route responses either match the parity matrix or update it with an
  intentional adapted classification.

## Milestone 4: Profiles, Playback, And Retained Requests

### Status

Planned

### Scope

- [ ] Complete the broad `SpeakSwiftlyServer` HTTP parity pass across voice
  profiles, text profiles, generation reads, playback controls, and retained
  request inspection.

### Tickets

- [ ] Implement voice profile list, design, clone, rename, reroll, and delete
  routes.
- [ ] Implement text profile style, active profile, stored profile, replacement,
  persistence load/save, reset, and factory-reset routes.
- [ ] Implement generation queue, job, and artifact read routes.
- [ ] Implement playback queue, playback state, pause, resume, and clear routes.
- [ ] Implement retained request list, detail, event, cancellation, and scoped
  cancellation routes.
- [ ] Add filesystem-boundary validation for audio paths, output paths, state
  roots, and profile resource roots.
- [ ] Add contract-style fixtures for representative response shapes.

### Exit Criteria

- [ ] Every route in the parity matrix is implemented, deferred with a blocker,
  or marked not applicable.
- [ ] Filesystem-facing routes have explicit readable failure behavior.
- [ ] Tests cover representative profile, playback, generation, and retained
  request workflows.

## Milestone 5: Local E2E And Operator Docs

### Status

Planned

### Scope

- [ ] Add opt-in real-tool verification and operator-facing documentation for
  running `SlitherSpeech` locally.

### Tickets

- [ ] Add an opt-in E2E lane gated by `SLITHER_SPEECH_TOOL_PATH`.
- [ ] Verify startup against a real `SpeakSwiftlyTool` artifact when configured.
- [ ] Verify health, readiness, a short speech request, request inspection, and
  graceful shutdown.
- [ ] Document how to point SlitherSpeech at a local or built
  `SpeakSwiftlyTool` artifact.
- [ ] Document local run, healthcheck, speech submission, request inspection,
  and shutdown flows.
- [ ] Update README with the current workspace purpose and first-run commands.

### Exit Criteria

- [ ] Baseline unit, lint, and type checks pass.
- [ ] The opt-in real-tool E2E lane passes when `SLITHER_SPEECH_TOOL_PATH` is
  configured.
- [ ] README and docs explain how to run and verify the service without relying
  on chat history.

## Backlog Candidates

- [ ] Add a Python FastMCP surface once HTTP parity is stable and the useful MCP
  shape can be curated instead of generated blindly.
- [ ] Add a process-pool mode if one shared `SpeakSwiftlyTool` process becomes a
  throughput bottleneck.
- [ ] Add generated OpenAPI diff checks against `SpeakSwiftlyServer`.
- [ ] Add saved HTTP response fixtures captured from a live `SpeakSwiftlyServer`
  run.
- [ ] Add packaging or install automation for locating or building
  `SpeakSwiftlyTool`.
- [ ] Add service-management integration only after local development behavior
  is stable.

## History

- 2026-05-12: Started Milestone 2 by adding the backend adapter boundary,
  `SpeakSwiftlyTool` launch-argument builder, JSONL request-line serialization,
  stdout event parsing, and retained per-request event snapshots.

- Initial roadmap created for the `SlitherSpeech` uv workspace and FastAPI HTTP
  parity plan.
- Completed the uv workspace foundation and first HTTP parity matrix.
