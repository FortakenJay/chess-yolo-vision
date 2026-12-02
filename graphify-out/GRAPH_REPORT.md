# Graph Report - chess-yolo-vision  (2026-12-02)

## Corpus Check
- 72 files · ~46,199 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 4, .pgn 4, .example 1)

## Summary
- 1339 nodes · 3631 edges · 69 communities (50 shown, 19 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 350 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e256738a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Move matching + camera model
- Session replay harness
- chess
- openings.py
- AI client + tier 3
- Change reader + YOLO
- PGN storage + coach bridge
- Board window drawing
- test_play.py
- Game session core
- UCI engines + loader
- numpy
- Confirm tiers + health
- calibration.py
- Coach memory (SQLite)
- E-paper screen render
- Coach service
- Calibration model
- Doctor + engine contract checks
- service.py
- chessreader/replay.py
- Coach game state (FEN)
- Session accept + ask
- Example + your engine
- main.py
- test_engines.py
- Session move decision
- FrameGrabber
- test_openings.py
- compare_occupancy
- Config: camera
- server.py
- Config: logging + pieces
- settings.py
- Config: reader
- .judge
- make_promotion_chooser
- CameraControl
- logging
- Config: confirm
- Pre-commit hooks
- __main__.py
- Config: engine
- Drift monitor
- Motion gate
- ._analyse_move
- Config: ai
- Config: calibration
- Config: coach
- ._follow_camera
- HTTP feed
- Config: health
- Config: storage
- Config: gate
- Config: openings
- Packaging
- LiveGame
- SessionRecorder
- .__init__
- build_wiki.py
- Frame
- Eval
- .on_mistake
- Analysis

## God Nodes (most connected - your core abstractions)
1. `GameSession` - 90 edges
2. `Calibration` - 55 edges
3. `Settings` - 46 edges
4. `CoachService` - 35 edges
5. `FrameGrabber` - 35 edges
6. `render()` - 30 edges
7. `MoveMatcher` - 28 edges
8. `run_replay()` - 28 edges
9. `resolve_path()` - 27 edges
10. `BoardCamera` - 26 edges

## Surprising Connections (you probably didn't know these)
- `make_camera()` --uses--> `BoardCamera`  [INFERRED]
  tests/scene.py → chessreader/geometry.py
- `render()` --uses--> `BoardCamera`  [INFERRED]
  tests/scene.py → chessreader/geometry.py
- `evaluate()` --uses--> `Phase`  [INFERRED]
  tools/eval_sessions.py → chessreader/session.py
- `make_camera()` --uses--> `Calibration`  [INFERRED]
  tests/scene.py → chessreader/calibration.py
- `render()` --uses--> `Calibration`  [INFERRED]
  tests/scene.py → chessreader/calibration.py

## Import Cycles
- None detected.

## Communities (69 total, 19 thin omitted)

### Community 0 - "Move matching + camera model"
Cohesion: 0.08
Nodes (6): BoardCamera, square_center(), MoveMatcher, Pipeline, test_faint_black_on_dark_move_still_scores(), score()

### Community 1 - "Session replay harness"
Cohesion: 0.05
Nodes (42): badge_corner(), cmd_play(), run_camera_command(), PlyReport, _print_report(), _record_new_moves(), run_replay(), _summarize() (+34 more)

### Community 2 - "chess"
Cohesion: 0.17
Nodes (22): _back_rank_mate(), _discovered(), _fork(), _hanging(), label(), mistake_motifs(), Motif, _name() (+14 more)

### Community 3 - "openings.py"
Cohesion: 0.14
Nodes (8): book_for(), default_book(), load_book(), OpeningBook, OpeningInfo, _parse_line(), book(), test_every_line_is_legal_and_well_formed()

### Community 4 - "AI client + tier 3"
Cohesion: 0.06
Nodes (22): AiConfig, AiError, ChatClient, clean(), connect(), load_env(), resolve(), Provider (+14 more)

### Community 5 - "Change reader + YOLO"
Cohesion: 0.09
Nodes (10): ChangeReader, OccupancyReader, Prepared, black_piece_on_dark(), change_px(), frame_with(), test_black_piece_on_dark_square_registers(), test_exposure_fit_thrown_off_does_not_shift_every_pixel() (+2 more)

### Community 6 - "PGN storage + coach bridge"
Cohesion: 0.15
Nodes (6): CoachBridge, SessionHooks, GameRecord, headers_of(), test_pgn_gets_eco_and_opening_tags(), test_pgn_still_saves_without_a_book()

### Community 7 - "Board window drawing"
Cohesion: 0.10
Nodes (24): click_outer_corners(), _confirm(), _draw_magnifier(), run_calibration(), _blend(), draw_badge(), draw_change(), draw_choices() (+16 more)

### Community 8 - "test_play.py"
Cohesion: 0.19
Nodes (6): fake_windows(), game(), frames(), test_keys_act_on_the_new_game_after_a_reset(), test_keys_start_reset_and_quit(), test_unknown_and_out_of_phase_keys_are_ignored()

### Community 9 - "Game session core"
Cohesion: 0.16
Nodes (3): GateUpdate, render_camera(), GameSession

### Community 10 - "UCI engines + loader"
Cohesion: 0.08
Nodes (12): Engine, EngineError, _OutOfTimeError, load_engine(), load_plugin(), find_stockfish(), UciEngine, test_configured_path_wins() (+4 more)

### Community 11 - "numpy"
Cohesion: 0.15
Nodes (13): calibration_from_outer_corners(), CalibrationError, local_contrast(), table_texture(), camera_frame(), render_board(), signed_area(), test_auto_detect_never_mirrors() (+5 more)

### Community 12 - "Confirm tiers + health"
Cohesion: 0.14
Nodes (9): average_results(), ConfirmSettings, ends_ok(), LlmJudge, Tier, tier1_ok(), tier2_ok(), Candidate (+1 more)

### Community 13 - "calibration.py"
Cohesion: 0.12
Nodes (18): auto_calibrate(), _auto_detect(), calibration_from_inner_corners(), calibration_from_middle_block(), canonical_grid(), detect_board(), edge_map(), find_grid() (+10 more)

### Community 14 - "Coach memory (SQLite)"
Cohesion: 0.16
Nodes (8): Memory, ordinal(), Recurrence, mistake(), test_first_occurrence_says_nothing(), test_ordinal(), test_streak_of_knight_forks(), test_takeback_forgets_mistakes()

### Community 15 - "E-paper screen render"
Cohesion: 0.14
Nodes (12): _eval_bar(), fit(), font(), render(), Screen, to_bmp(), to_png(), white_share() (+4 more)

### Community 16 - "Coach service"
Cohesion: 0.17
Nodes (5): CoachService, FeedItem, kinds(), play(), test_only_the_coached_side_is_judged_and_the_pick_carries_over()

### Community 17 - "Calibration model"
Cohesion: 0.09
Nodes (7): Calibration, load_reference(), _calibration_points(), _focal_from_homography(), orient_from_start(), load_calibration(), rotate_saved()

### Community 18 - "Doctor + engine contract checks"
Cohesion: 0.12
Nodes (15): cmd_ai(), cmd_doctor(), cmd_engine(), _connect(), _engine_source(), _reachable(), run_setup_command(), Check (+7 more)

### Community 19 - "service.py"
Cohesion: 0.16
Nodes (9): Coach, Comment, Settings, Judge, build_service(), coach(), engine(), service() (+1 more)

### Community 20 - "chessreader/replay.py"
Cohesion: 0.12
Nodes (9): _san_line(), _score_text(), to_analysis(), _calibration_for(), frames_from(), _game_start_index(), load_truth(), Line (+1 more)

### Community 21 - "Coach game state (FEN)"
Cohesion: 0.15
Nodes (14): GameState, placement(), Update, _after(), misread(), fen_after(), test_bad_read_is_rejected_and_game_carries_on(), test_castling_and_promotion() (+6 more)

### Community 23 - "Example + your engine"
Cohesion: 0.13
Nodes (3): ExampleEngine, MyEngine, test_side_to_move_scores_become_white_scores()

### Community 24 - "main.py"
Cohesion: 0.15
Nodes (7): build_parser(), cmd_check(), cmd_record(), prepare_camera(), bypass_proxy(), CameraUnreachableError, check_camera_network()

### Community 25 - "test_engines.py"
Cohesion: 0.15
Nodes (9): EngineWorker, main(), EngineSettings, test_a_broken_plugin_turns_analysis_off_instead_of_crashing(), test_a_wrong_setting_says_what_to_fix(), test_board_window_analysis_comes_from_any_engine(), test_engine_check_command(), test_the_judge_turns_mate_lines_into_big_scores() (+1 more)

### Community 27 - "FrameGrabber"
Cohesion: 0.09
Nodes (8): _initial_calibration(), opening_text(), run_play(), _wait_for_first_frame(), FrameGrabber, framesize_code(), test_framesize_lookup(), test_grabber_keeps_newest_frame()

### Community 28 - "test_openings.py"
Cohesion: 0.23
Nodes (8): board_after(), test_book_moves_from_the_start(), test_custom_start_has_no_opening(), test_first_moves_have_names(), test_known_lookups(), test_leaving_book_keeps_the_last_name(), test_lookup_does_not_change_the_board(), test_transposition_gets_the_same_name()

### Community 29 - "compare_occupancy"
Cohesion: 0.12
Nodes (5): compare_occupancy(), SyncMonitor, SyncReport, looks_like_start(), reset_game()

### Community 30 - "Config: camera"
Cohesion: 0.13
Nodes (15): camera, apply_controls, connect_timeout_s, extra_controls, framesize, hmirror, host, http_port (+7 more)

### Community 31 - "server.py"
Cohesion: 0.06
Nodes (11): Feed, load_game(), replay(), create_app(), EndIn, NewGameIn, PlayerIn, PositionIn (+3 more)

### Community 32 - "Config: logging + pieces"
Cohesion: 0.14
Nodes (13): logging, dir, level, pieces, conf, use_for_promotion, weights, record (+5 more)

### Community 33 - "settings.py"
Cohesion: 0.20
Nodes (12): AiSettings, CoachSettings, ConfirmTiers, GateSettings, HealthSettings, LoggingSettings, OpeningsSettings, PiecesSettings (+4 more)

### Community 34 - "Config: reader"
Cohesion: 0.15
Nodes (13): reader, height_scale, min_change_px, occlusion_fraction, off_board_weight, q_in, q_in_low, q_out (+5 more)

### Community 35 - ".judge"
Cohesion: 0.19
Nodes (4): move_label(), san_line(), test_fork_threat_is_announced(), test_normal_move_is_silent()

### Community 36 - "make_promotion_chooser"
Cohesion: 0.17
Nodes (5): make_promotion_chooser(), choose(), Detection, PieceDetector, test_promotion_is_a_queen_when_the_piece_model_cannot_load()

### Community 38 - "logging"
Cohesion: 0.15
Nodes (8): setup_logging(), load_settings(), resolve_path(), evaluate(), main(), Score, truth_at(), truth_positions()

### Community 39 - "Config: confirm"
Cohesion: 0.20
Nodes (10): confirm, clear_end_q, max_off_board, max_unexplained, min_end_ratio, min_score, t1_margin, t2_margin (+2 more)

### Community 40 - "Pre-commit hooks"
Cohesion: 0.20
Nodes (9): entry, id, language, name, pass_filenames, types, repos, hooks (+1 more)

### Community 41 - "__main__.py"
Cohesion: 0.12
Nodes (4): cmd_replay(), cmd_serve(), lan_ip(), main()

### Community 42 - "Config: engine"
Cohesion: 0.22
Nodes (9): engine, enabled, kind, multipv, options, path, plugin, show_best_moves (+1 more)

### Community 45 - "._analyse_move"
Cohesion: 0.27
Nodes (3): side(), Threat, opening_name()

### Community 46 - "Config: ai"
Cohesion: 0.29
Nodes (7): ai, base_url, check_unsure_moves, model, provider, review_model, timeout_s

### Community 47 - "Config: calibration"
Cohesion: 0.29
Nodes (7): calibration, canny_high, canny_low, detect_attempts, dir, max_reprojection_px, warp_size

### Community 48 - "Config: coach"
Cohesion: 0.29
Nodes (7): coach, db, mistake_cp, player, think_time_s, threat_cp, url

### Community 49 - "._follow_camera"
Cohesion: 0.16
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

### Community 61 - "build_wiki.py"
Cohesion: 0.29
Nodes (3): build(), main(), rewrite()

## Knowledge Gaps
- **1 isolated node(s):** `chessreader`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 496 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GameSession` connect `Game session core` to `Move matching + camera model`, `Session replay harness`, `Analysis`, `Change reader + YOLO`, `PGN storage + coach bridge`, `Board window drawing`, `logging`, `Drift monitor`, `Confirm tiers + health`, `Motion gate`, `Calibration model`, `._follow_camera`, `chessreader/replay.py`, `Session accept + ask`, `Session move decision`, `SessionRecorder`, `.__init__`, `compare_occupancy`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `GameSession` (e.g. with `_record_new_moves()` and `Calibration`) actually correct?**
  _`GameSession` has 22 INFERRED edges - model-reasoned connections that need verification._
- **What connects `chessreader` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `Move matching + camera model` be split into smaller, more focused modules?**
  _Cohesion score 0.0777323202805377 - nodes in this community are weakly interconnected._
- **Why does `MoveMatcher` connect `Move matching + camera model` to `Game session core`, `Confirm tiers + health`, `Session replay harness`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Calibration` (e.g. with `BoardCamera` and `_calibration_points()`) actually correct?**
  _`Calibration` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `Session replay harness` be split into smaller, more focused modules?**
  _Cohesion score 0.051929824561403506 - nodes in this community are weakly interconnected._