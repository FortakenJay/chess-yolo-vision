# LLM INDEX

Read this first. Then `SYSTEM.md`. Then the `_*.md` file for the folder you will touch. Do not load
`docs/humans/` unless you need to explain something to a person or edit those pages.

If these notes and the code disagree, the code wins: fix the note in the same change.

## Load order

1. `docs/llm/SYSTEM.md` — invariants that must survive any change
2. `docs/llm/FILEMAP.md` — where code lives
3. `docs/llm/DECISIONS.md` — settled choices; do not reopen them without being asked
4. The domain file matching what you edit

## Domain files

| File | Edit globs |
|---|---|
| `_engines.md` | `engines/**` `chessreader/engine.py` `chessreader/doctor.py` `tests/test_engine*.py` |
| `_ai.md` | `ai/**` `chessreader/confirm.py` (LlmJudge) `tests/test_ai.py` `.env.example` |
| `_vision.md` | `chessreader/**` except `engine.py`, `doctor.py`; `tests/test_{calibration,reader,matcher,replay,play,display,stream,openings}.py` `tools/**` |
| `_firmware.md` | `firmware/**` |

## Skills (in `.claude/skills/`)

| Skill | Use for |
|---|---|
| `plug-in-engine` | Adding or debugging an engine |
| `verify-change` | The checks before calling a change done |
| `figures-and-windows` | Any change to the OpenCV windows or the SVG figures in `docs/media` |
| `jih-et-al-voice` | Any prose a person will read |
| `navigate-codebase` | Finding things; the graphify graph |

Third-party UI/UX skills (`better-*`, `interface-review`, `teardown`, ...) are listed in
`skills-lock.json`; `npx skills install` restores them.

## Shared with Pawnder

`chessreader/`, `engines/`, `ai/`, their tests and `tools/` are the same files in
`FortakenJay/pawnder`, which adds a `coach/` folder. This repo is the source: change them here,
then copy the folders there. Keep `chessreader` free of imports from `coach`; it may only check
whether that package exists (`HAS_COACH` in `main.py` and `doctor.py`).

## Product in one paragraph

An ESP32 camera above a normal chess board sends frames to `chessreader/`, which reads each move by
scoring every legal move against what changed in the image. The accepted move goes to a PGN and to
the Board window, with an evaluation from the configured engine. The engine (`engines/`) is
swappable behind a small contract: Stockfish, any UCI program or a Python class. When `coach.url`
is set, each accepted position is also posted over HTTP to a listener. This repo stops there.

## Commands

```
python run.py doctor | play --start | engine check | engine analyse [game.pgn] | ai check | ai models
python run.py replay sessions/<folder> --pgn <game.pgn> | check | calibrate | view | record
python -m pytest -q          ruff check . && ruff format --check .          mypy
```
