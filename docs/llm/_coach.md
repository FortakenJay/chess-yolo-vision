# _coach

Globs: `coach/**` `chessreader/coach_bridge.py` `tests/test_coach_*.py`

## Flow

`POST /position {fen}` → `CoachService.position` (lock; `GameState.apply_fen`; enqueue job; return)
→ worker `_analyse_move(before, move)` → `Coach.judge` (`Judge.analyse` before/after) → if the coached
side erred: `mistake_motifs`, `Memory.add_mistake`, `most_recurring`, `Coach.on_mistake` → else
`Coach.threat` on the new position → `_post` feed item → `_refresh` e-paper image (bumps
`screen_version` only when a pixel changed).

## Decision (engine only)

- `loss = before.clamped(mover) − after.clamped(mover)`, clamp ±800.
- `blunder`: loss ≥ 300 or a missed mate in ≤ 3. `mistake`: loss ≥ `coach.mistake_cp`.
- Threat: not after a capture; `Judge.threat` gain ≥ `coach.threat_cp` or mate; and a motif in
  `SERIOUS_THREATS`.

## State and threads

`CoachService.lock` (RLock) guards game/feed/screen. One worker thread consumes `jobs`; jobs from an
older `game_id` are skipped (except `end`). `version` bumps on any UI change, `screen_version` on
e-paper change. Settings: `coach.config.Settings.load()`.

## HTTP (`server.py`)

`/position` `/game/new` `/game/end` `/player` (inputs) · `/api/state` `/board.svg` `/display.png`
`/api/demos` `/replay` `/` (page) · `/display.bmp` `/display/version` (ESP32). `state()["engine"]`
is the engine's name; `state()["ai"]` is `{enabled, provider, model, review_model}`; the page reads both.

## Gotchas

- FEN comparison is piece placement only.
- `GameState.apply_fen`: a FEN matching the position before the last move is a takeback; a FEN one
  different legal move away from that is a replaced move (`Update.replaced`).
- `opening_name` imports `chessreader.openings`; failures there are swallowed on purpose.
- `set_review`, `review_model`, the page's review card and `on_game_end` exist; nothing generates a
  review yet.
- Tests that need Stockfish skip on `EngineError`. `tests/test_engines.py` covers the coach with
  `ExampleEngine`, which always runs.
- UI changes: use the `pawnder-ui` skill.
