# Snakes That Sing

*...are learning to scream in my dreams...*

Python service experiments for Gale's TTS systems, starting with
`SlitherSpeech`.

## Table of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Development](#development)
- [Repo Structure](#repo-structure)
- [Release Notes](#release-notes)
- [License](#license)

## Overview

### Status

TBD

### What This Project Is

TBD

### Motivation

TBD

## Quick Start

This workspace is in bootstrap shape. Curious readers can run the current
FastAPI skeleton after syncing the uv workspace.

```bash
uv sync --all-packages
uv run --package slither-speech fastapi dev packages/slither-speech/src/slither_speech/app.py
```

## Usage

`SlitherSpeech` currently exposes initial health routes only:

```bash
curl http://127.0.0.1:8000/healthz
curl http://127.0.0.1:8000/readyz
```

The planned HTTP parity surface is tracked in
[docs/slither-speech-http-parity-matrix.md](./docs/slither-speech-http-parity-matrix.md).

## Development

Follow [AGENTS.md](./AGENTS.md) for current repo-local commands and delivery
rules. The implementation plan lives in
[docs/slither-speech-bootstrap-plan.md](./docs/slither-speech-bootstrap-plan.md).

## Repo Structure

```text
.
├── docs/
│   ├── slither-speech-bootstrap-plan.md
│   └── slither-speech-http-parity-matrix.md
├── packages/
│   └── slither-speech/
│       ├── src/slither_speech/
│       └── tests/
├── AGENTS.md
├── README.md
├── ROADMAP.md
├── pyproject.toml
└── uv.lock
```

## Release Notes

No releases have shipped yet. Notable planning and implementation changes are
tracked in [ROADMAP.md](./ROADMAP.md) until release notes are introduced.

## License

No license file has been added yet.
