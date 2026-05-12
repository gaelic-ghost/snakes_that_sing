# AGENTS.md

Use this file for durable repo-local guidance that Codex should follow before
changing code, docs, or workflow surfaces in this repository.

## Repository Scope

### What This File Covers

This root guidance covers the `snakes_that_sing` workspace, including the
`SlitherSpeech` FastAPI service under `packages/slither-speech`.

### Where To Look First

- `README.md` for the public project entrypoint.
- `ROADMAP.md` for milestone status and implementation order.
- `docs/slither-speech-bootstrap-plan.md` for the SlitherSpeech architecture and
  bootstrap plan.
- `docs/slither-speech-http-parity-matrix.md` for HTTP route parity decisions.
- `packages/slither-speech/` for the Python service implementation.

## Working Rules

### Change Scope

Keep changes aligned to the current roadmap milestone. If a task needs a new
service member, a shared Python package, MCP support, service-management
behavior, or a process-pool backend, surface that as a scope expansion before
implementing it.

### Source of Truth

Use `SpeakSwiftlyServer` as the HTTP parity source, `SpeakSwiftlyTool` as the
JSONL backend contract source, and the local docs in this repo as the planning
source. Do not invent route behavior when the parity matrix says to verify it
against the Swift sources first.

### Communication and Escalation

Call out any intentional divergence from `SpeakSwiftlyServer` before changing
route paths, request fields, response shapes, or accepted-request behavior.
Ask before committing machine-local tool paths, adding new package members, or
turning optional real-tool E2E checks into required validation.

## Commands

### Setup

```bash
uv sync --all-packages
```

### Validation

```bash
uv run --all-packages pytest
uv run --package slither-speech ruff check packages/slither-speech
uv run --package slither-speech mypy packages/slither-speech
```

### Optional Project Commands

```bash
uv run --package slither-speech fastapi dev packages/slither-speech/src/slither_speech/app.py
uv run --package slither-speech fastapi run packages/slither-speech/src/slither_speech/app.py
```

## Review and Delivery

### Review Expectations

Before handoff, report which validation commands ran and whether route or
documentation changes required parity-matrix updates. For route work, include
the affected HTTP family and the mapped `SpeakSwiftlyTool` operation.

### Definition of Done

Work is done when code, docs, and roadmap state agree; targeted validation has
run; and any skipped real-tool E2E checks are called out as optional or blocked
by missing local configuration.

## Safety Boundaries

### Never Do

- Do not commit `.env.local`, local `SpeakSwiftlyTool` artifact paths, generated
  audio, or machine-local dependency paths.
- Do not bypass `SpeakSwiftlyTool` by reaching directly into Swift internals from
  Python.
- Do not replace `SpeakSwiftlyServer` semantics with a Python-specific route
  shape without recording the divergence in the parity matrix.

### Ask Before

- Adding a second workspace member or shared Python package.
- Adding FastMCP, service-management, or process-pool behavior.
- Making real `SpeakSwiftlyTool` E2E checks mandatory.
- Changing public route paths, operation names, or accepted-request behavior.

## Local Overrides

No nested `AGENTS.md` files exist yet. If a future package adds one, the deeper
file refines this root guidance for work inside that package.
