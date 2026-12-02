# Graph Report - chess-yolo-vision  (2026-12-02)

## Corpus Check
- 56 files · ~38,891 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .pgn 2, .example 1)

## Summary
- 1096 nodes · 2919 edges · 56 communities (46 shown, 10 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 258 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `94952e36`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MoveMatcher
- test_replay.py
- Line
- Calibration
- AI client + tier 3
- Change reader + YOLO
- GameRecord
- Board window drawing
- LiveGame
- pieces
- UCI engines + loader
- BoardCamera
- session.py
- run_calibration
- test_leak.py
- openings.py
- numpy
- calibration.py
- Doctor + engine contract checks
- test_openings.py
- engine.py
- Settings
- GameSession
- Example + your engine
- main.py
- chess
- CameraControl
- FrameGrabber
- test_reader.py
- Engine
- Config: camera
- make_camera
- Config: logging + pieces
- settings.py
- Config: reader
- stream.py
- resolve_path
- logging
- Config: confirm
- Pre-commit hooks
- storage.py
- Config: engine
- Drift monitor
- Config: ai
- Config: calibration
- ._follow_camera
- Config: health
- Config: storage
- Config: gate
- Packaging
- test_display.py
- build_wiki.py

## God Nodes (most connected - your core abstractions)
1. `GameSession` - 90 edges
2. `Settings` - 57 edges
3. `Calibration` - 55 edges
4. `FrameGrabber` - 35 edges
5. `render()` - 30 edges
6. `MoveMatcher` - 28 edges
7. `GameRecord` - 28 edges
8. `run_replay()` - 28 edges
9. `BoardCamera` - 26 edges
10. `resolve_path()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `make_camera()` --uses--> `BoardCamera`  [INFERRED]
  tests/scene.py → chessreader/geometry.py
- `render()` --uses--> `BoardCamera`  [INFERRED]
  tests/scene.py → chessreader/geometry.py
- `test_render_board_with_and_without_a_question()` --uses--> `Phase`  [INFERRED]
  tests/test_display.py → chessreader/session.py
- `test_reset_starts_over_and_keeps_the_old_pgn()` --uses--> `Phase`  [INFERRED]
  tests/test_display.py → chessreader/session.py
- `test_moves_put_back_by_hand_are_taken_back()` --uses--> `Phase`  [INFERRED]
  tests/test_replay.py → chessreader/session.py

## Import Cycles
- None detected.

## Communities (56 total, 10 thin omitted)

### Community 0 - "MoveMatcher"
Cohesion: 0.10
Nodes (5): MotionGate, MoveMatcher, Pipeline, test_faint_black_on_dark_move_still_scores(), score()

### Community 1 - "test_replay.py"
Cohesion: 0.11
Nodes (12): _play(), _session_with_hand_off_board(), test_board_dots_follow_every_move(), test_camera_bumped_mid_game_is_followed(), test_dark_board_start_keeps_the_calibration_that_fits(), test_hand_resting_by_a_corner_is_not_a_move(), test_moves_put_back_by_hand_are_taken_back(), test_quick_players_never_cause_wrong_accepts() (+4 more)

### Community 2 - "Line"
Cohesion: 0.10
Nodes (9): _eval_text(), judge_game(), _score(), Line, UciEngine, test_a_uci_engine_with_no_options_still_runs(), test_side_to_move_scores_become_white_scores(), test_the_judge_turns_mate_lines_into_big_scores() (+1 more)

### Community 3 - "Calibration"
Cohesion: 0.12
Nodes (5): Calibration, load_reference(), _calibration_points(), _calibration_for(), test_save_load_roundtrip()

### Community 4 - "AI client + tier 3"
Cohesion: 0.07
Nodes (24): AiConfig, AiError, ChatClient, clean(), connect(), load_env(), resolve(), Provider (+16 more)

### Community 5 - "Change reader + YOLO"
Cohesion: 0.09
Nodes (5): ChangeReader, Detection, OccupancyReader, Prepared, test_shaded_empty_square_at_the_edge_reads_empty()

### Community 6 - "GameRecord"
Cohesion: 0.10
Nodes (7): CoachBridge, SessionHooks, GameRecord, test_after_a_game_the_log_says_where_to_review_it(), headers_of(), test_pgn_gets_eco_and_opening_tags(), test_pgn_still_saves_without_a_book()

### Community 7 - "Board window drawing"
Cohesion: 0.12
Nodes (20): _confirm(), _blend(), draw_badge(), draw_change(), draw_choices(), draw_eval_bar(), draw_grid(), draw_hud() (+12 more)

### Community 8 - "LiveGame"
Cohesion: 0.08
Nodes (11): LiveGame, _prompt(), Phase, Frame, fake_windows(), FakeGrabber, game(), frames() (+3 more)

### Community 9 - "pieces"
Cohesion: 0.50
Nodes (4): pieces, conf, use_for_promotion, weights

### Community 10 - "UCI engines + loader"
Cohesion: 0.13
Nodes (8): EngineError, load_engine(), load_plugin(), find_stockfish(), test_configured_path_wins(), test_none_found(), test_windows_path_on_another_computer_falls_back_to_path(), test_the_template_is_loaded_by_name_from_config()

### Community 11 - "BoardCamera"
Cohesion: 0.16
Nodes (3): BoardCamera, orient_from_start(), square_center()

### Community 12 - "session.py"
Cohesion: 0.06
Nodes (19): average_results(), ConfirmSettings, ends_ok(), LlmJudge, Tier, tier2_ok(), SyncMonitor, Candidate (+11 more)

### Community 13 - "run_calibration"
Cohesion: 0.17
Nodes (7): auto_calibrate(), _auto_detect(), replace_attempts(), run_calibration(), _initial_calibration(), run_play(), _wait_for_first_frame()

### Community 14 - "test_leak.py"
Cohesion: 0.18
Nodes (9): _base(), drill_url(), leak_motif(), review_url(), say_where_to_review(), LeakSettings, test_a_coachs_tactic_names_become_leaks(), test_links_point_at_the_players_own_pages() (+1 more)

### Community 15 - "openings.py"
Cohesion: 0.14
Nodes (8): book_for(), default_book(), load_book(), OpeningBook, OpeningInfo, _parse_line(), book(), test_every_line_is_legal_and_well_formed()

### Community 16 - "numpy"
Cohesion: 0.23
Nodes (14): calibration_from_outer_corners(), CalibrationError, order_corners(), camera_frame(), render_board(), signed_area(), test_auto_detect_extrapolates_outer_corners(), test_auto_detect_never_mirrors() (+6 more)

### Community 17 - "calibration.py"
Cohesion: 0.16
Nodes (12): calibration_from_inner_corners(), calibration_from_middle_block(), canonical_grid(), click_outer_corners(), detect_board(), _draw_magnifier(), find_grid(), find_inner_corners() (+4 more)

### Community 18 - "Doctor + engine contract checks"
Cohesion: 0.15
Nodes (11): cmd_engine(), _engine_source(), Check, check_engine(), _legal_pv(), passed(), report(), _white_score() (+3 more)

### Community 19 - "test_openings.py"
Cohesion: 0.21
Nodes (8): board_after(), test_book_moves_from_the_start(), test_custom_start_has_no_opening(), test_first_moves_have_names(), test_known_lookups(), test_leaving_book_keeps_the_last_name(), test_lookup_does_not_change_the_board(), test_transposition_gets_the_same_name()

### Community 20 - "engine.py"
Cohesion: 0.17
Nodes (9): Analysis, EngineWorker, _san_line(), _score_text(), to_analysis(), EngineSettings, test_a_broken_plugin_turns_analysis_off_instead_of_crashing(), test_board_window_analysis_comes_from_any_engine() (+1 more)

### Community 21 - "Settings"
Cohesion: 0.15
Nodes (7): cmd_ai(), cmd_engine_analyse(), _connect(), Services, load_settings(), Settings, test_promotion_is_a_queen_when_the_piece_model_cannot_load()

### Community 22 - "GameSession"
Cohesion: 0.06
Nodes (18): edge_map(), tier1_ok(), GateState, GateUpdate, MatchResult, looks_like_start(), render_camera(), reset_game() (+10 more)

### Community 23 - "Example + your engine"
Cohesion: 0.14
Nodes (3): ExampleEngine, MyEngine, test_the_coach_judges_with_a_home_made_engine()

### Community 24 - "main.py"
Cohesion: 0.14
Nodes (11): build_parser(), cmd_check(), cmd_play(), cmd_record(), main(), prepare_camera(), run_camera_command(), run_setup_command() (+3 more)

### Community 25 - "chess"
Cohesion: 0.26
Nodes (9): render(), assert_all_correct(), play_and_match(), test_en_passant(), test_no_change_gives_no_positive_move(), test_opening_with_captures_and_castling(), test_promotion_defaults_to_queen(), test_queenside_castling() (+1 more)

### Community 28 - "test_reader.py"
Cohesion: 0.26
Nodes (6): black_piece_on_dark(), change_px(), frame_with(), test_black_piece_on_dark_square_registers(), test_exposure_fit_thrown_off_does_not_shift_every_pixel(), test_texture_adds_nothing_on_a_nudged_square_edge()

### Community 30 - "Config: camera"
Cohesion: 0.13
Nodes (15): camera, apply_controls, connect_timeout_s, extra_controls, framesize, hmirror, host, http_port (+7 more)

### Community 31 - "make_camera"
Cohesion: 0.20
Nodes (5): make_camera(), table_texture(), setup(), test_pawn_stood_back_up_is_not_a_move(), add()

### Community 32 - "Config: logging + pieces"
Cohesion: 0.12
Nodes (16): coach, player, url, leak, url, username, openings, book (+8 more)

### Community 33 - "settings.py"
Cohesion: 0.15
Nodes (12): CalibrationSettings, CoachSettings, ConfirmTiers, GateSettings, HealthSettings, LoggingSettings, OpeningsSettings, PiecesSettings (+4 more)

### Community 34 - "Config: reader"
Cohesion: 0.15
Nodes (13): reader, height_scale, min_change_px, occlusion_fraction, off_board_weight, q_in, q_in_low, q_out (+5 more)

### Community 35 - "stream.py"
Cohesion: 0.24
Nodes (4): cmd_doctor(), _reachable(), CameraUnreachableError, check_camera_network()

### Community 36 - "resolve_path"
Cohesion: 0.19
Nodes (8): cmd_view(), load_calibration(), rotate_saved(), save_snapshot(), make_promotion_chooser(), choose(), PieceDetector, resolve_path()

### Community 37 - "logging"
Cohesion: 0.67
Nodes (3): logging, dir, level

### Community 39 - "Config: confirm"
Cohesion: 0.20
Nodes (10): confirm, clear_end_q, max_off_board, max_unexplained, min_end_ratio, min_score, t1_margin, t2_margin (+2 more)

### Community 40 - "Pre-commit hooks"
Cohesion: 0.20
Nodes (9): entry, id, language, name, pass_filenames, types, repos, hooks (+1 more)

### Community 42 - "Config: engine"
Cohesion: 0.22
Nodes (9): engine, enabled, kind, multipv, options, path, plugin, show_best_moves (+1 more)

### Community 43 - "Drift monitor"
Cohesion: 0.19
Nodes (3): compare_occupancy(), DriftMonitor, SyncReport

### Community 46 - "Config: ai"
Cohesion: 0.29
Nodes (7): ai, base_url, check_unsure_moves, model, provider, review_model, timeout_s

### Community 47 - "Config: calibration"
Cohesion: 0.29
Nodes (7): calibration, canny_high, canny_low, detect_attempts, dir, max_reprojection_px, warp_size

### Community 51 - "Config: health"
Cohesion: 0.33
Nodes (6): health, drift_every_s, drift_threshold, sync_every_moves, sync_min_confidence, track_min_px

### Community 52 - "Config: storage"
Cohesion: 0.33
Nodes (6): storage, black, exports_dir, record_frames, sessions_dir, white

### Community 53 - "Config: gate"
Cohesion: 0.40
Nodes (5): gate, min_stable_frames, motion_fraction, pixel_threshold, stable_time_s

### Community 58 - "test_display.py"
Cohesion: 0.27
Nodes (8): badge_corner(), played(), setup(), frame(), new_session(), test_badges_sharing_a_square_use_different_corners(), test_render_board_with_and_without_a_question(), test_reset_starts_over_and_keeps_the_old_pgn()

### Community 61 - "build_wiki.py"
Cohesion: 0.19
Nodes (3): build(), main(), rewrite()

## Knowledge Gaps
- **1 isolated node(s):** `chessreader`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 436 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GameSession` connect `GameSession` to `MoveMatcher`, `test_replay.py`, `Calibration`, `Change reader + YOLO`, `GameRecord`, `Board window drawing`, `LiveGame`, `BoardCamera`, `session.py`, `Drift monitor`, `engine.py`, `Settings`, `test_display.py`, `build_wiki.py`, `make_camera`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `GameSession` (e.g. with `_record_new_moves()` and `Calibration`) actually correct?**
  _`GameSession` has 22 INFERRED edges - model-reasoned connections that need verification._
- **What connects `chessreader` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `MoveMatcher` be split into smaller, more focused modules?**
  _Cohesion score 0.09565217391304348 - nodes in this community are weakly interconnected._
- **Why does `Settings` connect `Settings` to `MoveMatcher`, `settings.py`, `test_replay.py`, `stream.py`, `resolve_path`, `Calibration`, `Board window drawing`, `LiveGame`, `session.py`, `run_calibration`, `test_leak.py`, `Doctor + engine contract checks`, `GameSession`, `main.py`, `test_display.py`, `make_camera`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 28 inferred relationships involving `Settings` (e.g. with `cmd_ai()` and `cmd_doctor()`) actually correct?**
  _`Settings` has 28 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_replay.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._