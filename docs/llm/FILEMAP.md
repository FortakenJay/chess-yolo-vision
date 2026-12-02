# FILEMAP

```
run.py                      -> chessreader.main:main
config.yaml                 every setting (engine first)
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
| `data/demo_fork.pgn` | The bundled game `engine analyse` walks by default |

## ai/ — optional AI client (tier 3)

| File | Holds |
|---|---|
| `providers.py` | `Provider`, `PROVIDERS` table, `AUTO_ORDER` |
| `client.py` | `resolve` (settings + env -> `AiConfig` or reason), `ChatClient.chat/models`, `connect`, `load_env`, `clean`, `AiError` |

## chessreader/ — the camera

| File | Holds |
|---|---|
| `main.py` | Every command; `build_parser`, `main`; `HAS_COACH` |
| `doctor.py` | `cmd_doctor`, `cmd_engine`, `cmd_engine_analyse` (`judge_game`), `cmd_ai` |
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
| `coach_bridge.py` | `CoachBridge`: posts each accepted position to `coach.url`, if set |
| `leak.py` | Links into LEAK (the training site): `import_url`, `review_url`, `drill_url`, `leak_motif`. Off without `leak.username` |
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
| `models/pieces.pt` | YOLO piece detector, 13 classes |
| `.github/workflows/` | `ci.yml`, `release.yml`, `wiki.yml` |
| `graphify-out/` | Code graph: `GRAPH_REPORT.md`, `graph.json`, `graph.html` |
| `.claude/skills/` | Project skills |
