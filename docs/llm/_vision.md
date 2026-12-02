# _vision

Globs: `chessreader/**` (except `engine.py`, `coach_bridge.py`, `doctor.py`) `tools/**` and the
vision tests.

Read `docs/humans/How-it-works.md` before changing behaviour here: it holds the maths and the
measured numbers each threshold came from.

## Pipeline

`FrameGrabber` (newest frame) → `GameSession.process(frame, ts)` → `MotionGate` (still?) →
`tracking` (camera shifted? move the calibration) → `ChangeReader.change_probability` (vs. the
reference frame of the last accepted position) → `MoveMatcher` (score every legal move; best, margin,
unexplained, off-board) → `_decide`: nothing / covered / takeback / adjusted piece / weak →
`tier1_ok` → vote (`average_results`, `tier2_ok`) → optional tier 3 → ask (`Phase.ASK_USER`) →
`_accept` → `GameRecord.add_move` → hooks (`on_move`, `analyse`).

## Rules

- 0 wrong accepts. Verify with `python tools/eval_sessions.py` and `python run.py replay`. For a
  refactor, replays must be byte-identical before and after.
- `session.py` stays UI-free. Windows and keys live in `play.py` only.
- A fix for something seen live ships with a test that fails on the code before it
  (`tests/scene.py` renders the scene).
- Thresholds live in `config.yaml` / `settings.py`, each with a comment and a row in
  `docs/humans/Configuration.md`.
- The engine and the coach attach through `SessionHooks`; the session knows neither.

## Gotchas

- `settings.ai.check_unsure_moves` gates tier 3; the judge is `LlmJudge.from_settings(settings.ai)`.
- `Phase.WAIT_LLM` and `_check_llm` keep their names; they now wait on `ai/`.
- `ultralytics` is imported lazily in `reader.PieceDetector` and is an optional extra.
- `camera.host` defaults to `chesscam.local` in `config.yaml` (phone hotspot); the pydantic default
  is still `192.168.4.1` (the camera's own hotspot).
- `sessions/` is git-ignored: replay-based checks only run where games were recorded. Say so when
  they could not be run.
