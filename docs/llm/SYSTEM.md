# SYSTEM invariants

Break one of these and the product is wrong even if every test passes.

## Game record

1. **The engine never decides which move was played.** `chessreader/confirm.py` uses pixels and
   legality only. Tiers: 1 auto-accept, 2 re-read and average, 3 optional AI pick from a closed
   list, 4 ask the player.
2. **Zero wrong accepts.** An unsure move becomes a question, never a guess. The bar for any change
   to `chessreader/`: `tools/eval_sessions.py` reports 0 wrong frames and `replay` reports 0 wrong
   accepts on the recorded sessions.
3. **`session.py` has no UI.** `play.py` (live) and `replay.py` (recorded) drive the same
   `GameSession`, so replay tests the real code.
4. **The PGN is rewritten after every move** via a temp file. A failed write is logged and retried;
   it never stops the game.

## Engine socket (`engines/`)

5. **One contract:** `Engine.analyse(board, time_s, lines) -> list[Line]`, best first, at least one
   line with a legal first move.
6. **Scores cross the socket from White's point of view.** `Line.for_side_to_move` converts.
7. **`engines/` imports nothing from `chessreader/`, `coach/` or `ai/`.**
8. **Engine failures degrade, never crash.** A plugin that fails to load turns analysis off
   (`EngineWorker`) or prints the reason (`engine check`). A plugin that raises on one position
   skips that position.
9. **Only set UCI options the engine announces.** A home-made engine may have no `Threads`,
   `MultiPV` or `UCI_ShowWDL`.

## AI client (`ai/`, optional tier 3)

10. **Off by default.** Nothing in the default path needs a key or the network.
11. **Tier 3 may only return a move from the candidate list** it was given; anything else is ignored
    and the player is asked.
12. **Keys live in `.env` only.** Never in `config.yaml`, code, logs, docs or screenshots. Do not
    read or print `.env`.
13. **`ai/` imports nothing from the other packages.** Provider differences are data
    (`providers.py`) or handled by `ChatClient._adapt`, not by per-provider code paths.

## The seam to a coach

14. **`chessreader` never imports `coach`.** It may check that the package exists (`HAS_COACH`) to
    offer the `coach` command. Pawnder shares these files unchanged; an import would break this repo.
15. **Nothing blocks the camera loop.** `CoachBridge` posts from a background thread; a listener
    that is down costs one log line.

## Repo

16. **`config.yaml` is the one place for settings**; each key is a pydantic field in
    `chessreader/settings.py` and a row in `docs/humans/Configuration.md`.
17. **Docs move with the code**: `docs/humans/` for people, `docs/llm/` for agents, in the same change.
18. **Runtime folders are never committed**: `calib/ exports/ sessions/ logs/ captures/ recordings/
    .env engines/bin/`, firmware `wifi_config.h`.
