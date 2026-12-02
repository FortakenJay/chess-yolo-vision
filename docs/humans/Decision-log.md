# Decision log

What was chosen, what was considered, and why. Newest first.

## 2026-12-02 · Two repos: the eyes, and the eyes plus a coach

**Chose:** this repo holds the camera and the engine socket and stops at the record. Pawnder is
this code, file for file, plus a `coach/` folder.
**Considered:** one repo with the coach inside it (tried first, then undone); Pawnder as an add-on
that installs this repo as a package.
**Why:** someone plugging in their own engine should get the board reader without a coach to wade
through. One repo blurred that. A package dependency was the tidy answer on paper, but the reader
is an app with its own config, calibration and model files, not a library. So the shared folders
are identical copies, `chessreader` checks whether a `coach/` folder exists before offering the
`coach` command, and shared fixes land here first.

## 2026-12-02 · The engine is a socket

**Chose:** one contract in `engines/base.py` (`analyse(board, time_s, lines) -> [Line]`), with
Stockfish, any UCI program or a Python class behind it, picked in `config.yaml`.
**Considered:** keeping Stockfish hard-wired and telling people to point `engine.path` at their own
UCI binary.
**Why:** a chess club wanted to plug in an engine its members wrote. A path swap only
works for a finished UCI program, and the code assumed options a young engine doesn't have
(`Threads`, `MultiPV`, WDL). A Python contract lets someone start with one evaluation function.
The 13-check contract test tells them what is wrong before a game does.

## 2026-12-02 · Scores cross the socket from White's side

**Chose:** `Line.cp` and `Line.mate` are always from White's point of view, with
`Line.for_side_to_move()` to convert.
**Considered:** side-to-move scores, which is what most searches produce.
**Why:** the eval bar and the PGN think in White's terms, and UCI adapters already
convert. One convention at the boundary means the sign bug can only live in one place, and the
checker tests exactly that place.

## 2026-12-02 · One small AI client instead of a vendor SDK

**Chose:** the optional tier 3 (an AI breaks a tie between unsure moves) goes through one
OpenAI-compatible client with a table of providers. Any key works; Gemini's is free.
**Considered:** keeping the Anthropic SDK it was first written against.
**Why:** an off-by-default feature should not pin a vendor or a dependency. The same client words
the coach's comments in Pawnder.

## 2026-12-02 · Settings in config.yaml, secrets in .env

**Chose:** every setting in `config.yaml`. `.env` holds API keys only.
**Why:** one place to configure.

## 2026-12-02 · Third-party agent skills are locked, not committed

**Chose:** commit `skills-lock.json` and the project's own skills in `.claude/skills/`. Restore the
UI/UX skill pack with `npx skills install`.
**Considered:** committing the installed skill folders.
**Why:** they are 38 MB of someone else's work under their own licenses. A lock file is the honest
way to depend on them.

## 2026-10-17 · Read moves from change, not from piece detection

**Chose:** compare the board before and after, and pick the legal move that best explains the change.
**Considered:** a YOLO piece detector on every frame, building a FEN from boxes.
**Why:** measured on this camera, YOLO found 9 to 15 of 32 pieces in the starting position and
called most of them knights. The change-based reader needs no piece recognition, works with any
set, and python-chess guarantees the result is legal. YOLO is kept for one job: telling what a pawn
promoted to.

## 2026-10-17 · The engine never decides which move was played

**Chose:** unsure moves are re-read, then asked of the player.
**Considered:** breaking ties with the engine's preference.
**Why:** then every blunder would be "corrected" into a good move. The record must be what happened.

*Jih et al., 2026*
