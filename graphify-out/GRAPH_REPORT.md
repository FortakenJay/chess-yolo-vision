# Graph Report - chess-yolo-vision  (2026-12-02)

## Corpus Check
- 54 files · ~38,309 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .pgn 2, .example 1)

## Summary
- 1069 nodes · 2874 edges · 45 communities (36 shown, 9 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 279 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7b713a71`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Move matching + camera model
- Session replay harness
- Line
- OccupancyReader
- AI client + tier 3
- Change reader + YOLO
- test_openings.py
- Board window drawing
- LiveGame
- pieces
- UCI engines + loader
- confirm.py
- run_calibration
- numpy
- Doctor + engine contract checks
- engine.py
- GameSession
- Example + your engine
- main.py
- chess
- FrameGrabber
- compare_occupancy
- Config: camera
- Config: logging + pieces
- settings.py
- Config: reader
- Settings
- eval_sessions.py
- Config: confirm
- Pre-commit hooks
- Config: engine
- Drift monitor
- Motion gate
- Config: ai
- Config: calibration
- ._follow_camera
- Config: health
- Config: storage
- Config: gate
- Config: openings
- Packaging
- test_display.py
- build_wiki.py

## God Nodes (most connected - your core abstractions)
1. `GameSession` - 92 edges
2. `Settings` - 57 edges
3. `Calibration` - 56 edges
4. `FrameGrabber` - 36 edges
5. `render()` - 30 edges
6. `LiveGame` - 29 edges
7. `MoveMatcher` - 28 edges
8. `run_replay()` - 28 edges
9. `BoardCamera` - 27 edges
10. `resolve_path()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `render()` --uses--> `Calibration`  [INFERRED]
  tests/scene.py → chessreader/calibration.py
- `test_board_dots_follow_every_move()` --uses--> `Calibration`  [INFERRED]
  tests/test_replay.py → chessreader/calibration.py
- `test_moves_put_back_by_hand_are_taken_back()` --uses--> `Calibration`  [INFERRED]
  tests/test_replay.py → chessreader/calibration.py
- `evaluate()` --uses--> `Calibration`  [INFERRED]
  tools/eval_sessions.py → chessreader/calibration.py
- `evaluate()` --uses--> `GateState`  [INFERRED]
  tools/eval_sessions.py → chessreader/gating.py

## Import Cycles
- None detected.

## Communities (45 total, 9 thin omitted)

### Community 0 - "Move matching + camera model"
Cohesion: 0.06
Nodes (18): BoardCamera, square_center(), MoveMatcher, Pipeline, render(), assert_all_correct(), play_and_match(), setup() (+10 more)

### Community 1 - "Session replay harness"
Cohesion: 0.07
Nodes (23): _calibration_for(), frames_from(), _game_start_index(), load_truth(), PlyReport, _print_report(), _record_new_moves(), run_replay() (+15 more)

### Community 2 - "Line"
Cohesion: 0.10
Nodes (9): cmd_engine_analyse(), _eval_text(), judge_game(), _score(), Line, UciEngine, test_a_uci_engine_with_no_options_still_runs(), test_side_to_move_scores_become_white_scores() (+1 more)

### Community 4 - "AI client + tier 3"
Cohesion: 0.06
Nodes (24): AiConfig, AiError, ChatClient, clean(), connect(), load_env(), resolve(), Provider (+16 more)

### Community 5 - "Change reader + YOLO"
Cohesion: 0.09
Nodes (9): ChangeReader, Detection, Prepared, black_piece_on_dark(), change_px(), frame_with(), test_black_piece_on_dark_square_registers(), test_exposure_fit_thrown_off_does_not_shift_every_pixel() (+1 more)

### Community 6 - "test_openings.py"
Cohesion: 0.05
Nodes (22): CoachBridge, default_book(), load_book(), OpeningBook, OpeningInfo, _parse_line(), SessionHooks, GameRecord (+14 more)

### Community 7 - "Board window drawing"
Cohesion: 0.12
Nodes (17): _blend(), draw_badge(), draw_change(), draw_choices(), draw_eval_bar(), draw_grid(), draw_hud(), draw_mask_outline() (+9 more)

### Community 8 - "LiveGame"
Cohesion: 0.09
Nodes (10): LiveGame, _prompt(), Frame, fake_windows(), FakeGrabber, game(), frames(), test_keys_act_on_the_new_game_after_a_reset() (+2 more)

### Community 9 - "pieces"
Cohesion: 0.50
Nodes (4): pieces, conf, use_for_promotion, weights

### Community 10 - "UCI engines + loader"
Cohesion: 0.09
Nodes (10): Engine, EngineError, _OutOfTimeError, load_engine(), load_plugin(), find_stockfish(), test_configured_path_wins(), test_none_found() (+2 more)

### Community 12 - "confirm.py"
Cohesion: 0.20
Nodes (7): average_results(), ConfirmSettings, ends_ok(), tier1_ok(), tier2_ok(), Candidate, MatchResult

### Community 13 - "run_calibration"
Cohesion: 0.20
Nodes (4): auto_calibrate(), run_calibration(), _initial_calibration(), _wait_for_first_frame()

### Community 17 - "numpy"
Cohesion: 0.05
Nodes (43): _auto_detect(), Calibration, calibration_from_inner_corners(), calibration_from_middle_block(), calibration_from_outer_corners(), CalibrationError, canonical_grid(), click_outer_corners() (+35 more)

### Community 18 - "Doctor + engine contract checks"
Cohesion: 0.15
Nodes (12): cmd_doctor(), cmd_engine(), _engine_source(), _reachable(), Check, check_engine(), _legal_pv(), passed() (+4 more)

### Community 20 - "engine.py"
Cohesion: 0.15
Nodes (8): Analysis, EngineWorker, _san_line(), _score_text(), to_analysis(), EngineSettings, test_a_broken_plugin_turns_analysis_off_instead_of_crashing(), test_board_window_analysis_comes_from_any_engine()

### Community 22 - "GameSession"
Cohesion: 0.08
Nodes (8): Tier, GateUpdate, looks_like_start(), GameSession, run(), MoveLog, add(), evaluate()

### Community 24 - "main.py"
Cohesion: 0.10
Nodes (14): build_parser(), cmd_check(), cmd_play(), cmd_record(), main(), prepare_camera(), run_camera_command(), run_setup_command() (+6 more)

### Community 25 - "chess"
Cohesion: 0.11
Nodes (6): MyEngine, test_a_wrong_setting_says_what_to_fix(), test_engine_analyse_shows_any_engine_judging_a_game(), test_engine_check_command(), test_the_coach_judges_with_a_home_made_engine(), test_the_judge_turns_mate_lines_into_big_scores()

### Community 30 - "Config: camera"
Cohesion: 0.13
Nodes (15): camera, apply_controls, connect_timeout_s, extra_controls, framesize, hmirror, host, http_port (+7 more)

### Community 32 - "Config: logging + pieces"
Cohesion: 0.15
Nodes (12): coach, player, url, logging, dir, level, record, dir (+4 more)

### Community 33 - "settings.py"
Cohesion: 0.09
Nodes (15): replace_attempts(), CalibrationSettings, CameraSettings, CoachSettings, ConfirmTiers, GateSettings, HealthSettings, LoggingSettings (+7 more)

### Community 34 - "Config: reader"
Cohesion: 0.15
Nodes (13): reader, height_scale, min_change_px, occlusion_fraction, off_board_weight, q_in, q_in_low, q_out (+5 more)

### Community 36 - "Settings"
Cohesion: 0.10
Nodes (14): cmd_ai(), _connect(), cmd_view(), load_calibration(), save_snapshot(), book_for(), make_promotion_chooser(), choose() (+6 more)

### Community 38 - "eval_sessions.py"
Cohesion: 0.22
Nodes (4): main(), Score, truth_at(), truth_positions()

### Community 39 - "Config: confirm"
Cohesion: 0.20
Nodes (10): confirm, clear_end_q, max_off_board, max_unexplained, min_end_ratio, min_score, t1_margin, t2_margin (+2 more)

### Community 40 - "Pre-commit hooks"
Cohesion: 0.20
Nodes (9): entry, id, language, name, pass_filenames, types, repos, hooks (+1 more)

### Community 42 - "Config: engine"
Cohesion: 0.22
Nodes (9): engine, enabled, kind, multipv, options, path, plugin, show_best_moves (+1 more)

### Community 46 - "Config: ai"
Cohesion: 0.29
Nodes (7): ai, base_url, check_unsure_moves, model, provider, review_model, timeout_s

### Community 47 - "Config: calibration"
Cohesion: 0.29
Nodes (7): calibration, canny_high, canny_low, detect_attempts, dir, max_reprojection_px, warp_size

### Community 49 - "._follow_camera"
Cohesion: 0.29
Nodes (3): board_mask(), CameraTracker, Shift

### Community 51 - "Config: health"
Cohesion: 0.33
Nodes (6): health, drift_every_s, drift_threshold, sync_every_moves, sync_min_confidence, track_min_px

### Community 52 - "Config: storage"
Cohesion: 0.33
Nodes (6): storage, black, exports_dir, record_frames, sessions_dir, white

### Community 53 - "Config: gate"
Cohesion: 0.40
Nodes (5): gate, min_stable_frames, motion_fraction, pixel_threshold, stable_time_s

### Community 54 - "Config: openings"
Cohesion: 0.50
Nodes (4): openings, book, enabled, show_book_moves

### Community 58 - "test_display.py"
Cohesion: 0.21
Nodes (9): badge_corner(), reset_game(), played(), setup(), frame(), new_session(), test_badges_sharing_a_square_use_different_corners(), test_render_board_with_and_without_a_question() (+1 more)

### Community 61 - "build_wiki.py"
Cohesion: 0.29
Nodes (3): build(), main(), rewrite()

## Knowledge Gaps
- **1 isolated node(s):** `chessreader`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 422 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GameSession` connect `GameSession` to `Move matching + camera model`, `Session replay harness`, `OccupancyReader`, `AI client + tier 3`, `Change reader + YOLO`, `test_openings.py`, `Board window drawing`, `LiveGame`, `confirm.py`, `numpy`, `engine.py`, `FrameGrabber`, `Settings`, `eval_sessions.py`, `session.py`, `Drift monitor`, `Motion gate`, `._follow_camera`, `test_display.py`?**
  _High betweenness centrality (0.112) - this node is a cross-community bridge._
- **Are the 28 inferred relationships involving `GameSession` (e.g. with `LiveGame` and `looks_like_start()`) actually correct?**
  _`GameSession` has 28 INFERRED edges - model-reasoned connections that need verification._
- **What connects `chessreader` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `Move matching + camera model` be split into smaller, more focused modules?**
  _Cohesion score 0.05775803144224197 - nodes in this community are weakly interconnected._
- **Why does `Calibration` connect `numpy` to `Move matching + camera model`, `Session replay harness`, `OccupancyReader`, `Settings`, `test_openings.py`, `Board window drawing`, `LiveGame`, `session.py`, `eval_sessions.py`, `run_calibration`, `GameSession`, `main.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 28 inferred relationships involving `Settings` (e.g. with `cmd_ai()` and `cmd_doctor()`) actually correct?**
  _`Settings` has 28 INFERRED edges - model-reasoned connections that need verification._
- **Should `Session replay harness` be split into smaller, more focused modules?**
  _Cohesion score 0.07372549019607844 - nodes in this community are weakly interconnected._