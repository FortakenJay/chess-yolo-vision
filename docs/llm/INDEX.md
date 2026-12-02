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
| `_engines.md` | `engines/**` `chessreader/engine.py` `coach/judge.py` `tests/test_engine*.py` |
| `_ai.md` | `ai/**` `chessreader/confirm.py` (LlmJudge) `tests/test_ai.py` `.env.example` |
| `_coach.md` | `coach/**` `chessreader/coach_bridge.py` `tests/test_coach_*.py` |
| `_vision.md` | `chessreader/**` except `engine.py`, `coach_bridge.py`, `doctor.py`; `tests/test_{calibration,reader,matcher,replay,play,display,stream,openings}.py` `tools/**` |
| `_firmware.md` | `firmware/**` |

## Skills (in `.claude/skills/`)

| Skill | Use for |
|---|---|
| `plug-in-engine` | Adding or debugging an engine |
| `swap-ai-provider` | Changing or adding an AI provider |
| `verify-change` | The checks before calling a change done |
| `pawnder-ui` | Any change to the web page, e-paper image, OpenCV windows or SVG figures |
| `jih-et-al-voice` | Any prose a person will read |
| `navigate-codebase` | Finding things; the graphify graph |

Third-party UI/UX skills (`better-*`, `interface-review`, `teardown`, ...) are listed in
`skills-lock.json`; `npx skills install` restores them.

## Product in one paragraph

An ESP32 camera above a normal chess board sends frames to `chessreader/`, which reads each move by
scoring every legal move against what changed in the image. The accepted move goes to the Board
window (with an evaluation from the configured engine), to a PGN, and over HTTP to `coach/`, which
asks the engine whether it was a mistake, names the tactic, checks memory for a recurring pattern,
and has an AI word one sentence. The sentence shows on a web page and an e-paper screen. The engine
(`engines/`) and the AI (`ai/`) are swappable behind small contracts.

## Commands

```
python run.py doctor | play --start | coach [--replay x.pgn] | engine check | ai check | ai models
python run.py replay sessions/<folder> --pgn <game.pgn> | check | calibrate | view | record
python -m pytest -q          ruff check . && ruff format --check .          mypy
```
