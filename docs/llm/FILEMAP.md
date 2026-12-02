# FILEMAP

```
run.py                      -> chessreader.main:main
config.yaml                 every setting (engine, ai, coach first)
.env.example                AI key template; .env is git-ignored
pyproject.toml              deps, ruff, mypy, pytest. extras: dev, yolo
```

## engines/ — the engine socket

| File | Holds |
|---|---|
| `base.py` | `Engine` (ABC), `Line`, `EngineError`. The whole contract |
| `uci.py` | `UciEngine` (any UCI program), `find_stockfish` |
| `loader.py` | `load_engine(kind, path, plugin, options)`; `load_plugin("module:Class")` |
| `check.py` | `check_engine` (13 contract checks), `report`, `passed` |
| `example_engine.py` | `ExampleEngine` "Woodpusher": negamax, alpha-beta, quiescence, PSTs |
| `my_engine.py` | `MyEngine`: the template a forker edits |

## ai/ — the AI socket

| File | Holds |
|---|---|
| `providers.py` | `Provider`, `PROVIDERS` table, `AUTO_ORDER` |
| `client.py` | `resolve` (settings + env -> `AiConfig` or reason), `ChatClient.chat/models`, `connect`, `load_env`, `clean`, `AiError` |

## coach/ — Pawnder

| File | Holds |
|---|---|
| `__main__.py` | `main(argv, config)`: `serve` (default), `replay`; `build_service` |
| `config.py` | `Settings.load()` from `config.yaml` |
| `judge.py` | `Judge` (engine + FEN cache + `threat`), `Eval`, `san_line` |
| `coach.py` | `Coach.judge/threat/on_mistake/on_threat`, `LIVE_SYSTEM`, `MoveReport`, `Comment`, templates |
| `motifs.py` | `mistake_motifs`, `tactic_motifs`, `Motif` |
| `game.py` | `GameState.apply_fen` -> `Update` (move / takeback / same / rejected) |
| `memory.py` | `Memory` (SQLite), `Recurrence` |
| `display.py` | `Screen`, `render`, `to_bmp`, `to_png` (e-paper image) |
| `service.py` | `CoachService`: inputs, worker thread, `state()`, screen refresh |
| `server.py` | `create_app` (FastAPI routes), `Replayer` |
| `replay.py` | `replay`, `HttpFeed`, `misread` |
| `static/index.html` | The web page: one file, no build step |
| `data/*.pgn` | Three demo games (Black walks into a knight fork in each) |

## chessreader/ — the camera half

| File | Holds |
|---|---|
| `main.py` | Every command; `build_parser`, `main` |
| `doctor.py` | `cmd_doctor`, `cmd_engine`, `cmd_ai` |
| `settings.py` | Pydantic models for all of `config.yaml`; `load_settings`, `resolve_path` |
| `stream.py` | `FrameGrabber`, `CameraControl`, network checks |
| `calibration.py` | Board detection, homography, `Calibration`, manual corners |
| `geometry.py` | `BoardCamera`: camera model, piece outlines |
| `gating.py` | `MotionGate`: is the board still |
| `tracking.py` | Follows camera shifts between frames |
| `reader.py` | `ChangeReader` (change map), occupancy, `PieceDetector` (YOLO, promotions only) |
| `matcher.py` | `MoveMatcher`: scores every legal move |
| `confirm.py` | Tiers 1 to 4, `LlmJudge` (tier 3 via `ai/`) |
| `health.py` | Sync and drift checks |
| `session.py` | `GameSession`: one game, no UI; `SessionHooks`, `Phase` |
| `play.py` | `LiveGame` (windows, keys), `Services`, `render_board`, `render_camera` |
| `replay.py` | `run_replay`: a recorded session through the live pipeline |
| `engine.py` | `EngineWorker` (background thread on the socket), `Analysis`, `to_analysis` |
| `coach_bridge.py` | `CoachBridge`: posts moves to the coach |
| `storage.py` | `GameRecord` (PGN), `SessionRecorder` |
| `openings.py`, `data/openings.tsv` | Opening book: 1,370 lines |
| `display.py` | OpenCV drawing helpers |

## Around

| Path | Holds |
|---|---|
| `tests/` | pytest. `scene.py` renders synthetic camera scenes. `data/tiny_uci_engine.py` is a UCI engine with no options |
| `tools/eval_sessions.py` | Scores recorded sessions frame by frame against `session_timelines.json` |
| `tools/make_figures.py` | Regenerates `docs/media/fig1-camera.jpg` and `fig2-board.jpg` from a session |
| `tools/build_wiki.py` | Flattens `docs/` for the GitHub Wiki |
| `firmware/CameraWebServer/` | Camera sketch (Espressif example, modified) |
| `firmware/EinkCoach/` | E-paper sketch |
| `models/pieces.pt` | YOLO piece detector, 13 classes |
| `.github/workflows/` | `ci.yml`, `release.yml`, `wiki.yml` |
| `graphify-out/` | Code graph: `GRAPH_REPORT.md`, `graph.json`, `graph.html` |
| `.claude/skills/` | Project skills |
