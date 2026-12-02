# Decision log

What was chosen, what was considered, and why. Newest first.

## 2026-12-02 · One repo for the camera and the coach

**Chose:** bring the coach (built as a separate hackathon repo, `pawnder`) into this repo as `coach/`.
**Considered:** two repos linked by HTTP only.
**Why:** a fork should be one clone. The two halves still run as separate processes and talk over
HTTP, so the boundary survives without the second repo. The hackathon repo stays as it was submitted.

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
**Why:** the eval bar, the PGN and the coach all think in White's terms, and UCI adapters already
convert. One convention at the boundary means the sign bug can only live in one place, and the
checker tests exactly that place.

## 2026-12-02 · Any AI with a key, Gemini by default

**Chose:** one OpenAI-compatible client, a table of providers, `ai.provider: auto` that follows
whichever key is in `.env`. Default provider: Gemini, because its key is free.
**Considered:** keeping NVIDIA Nemotron on Nebius (the hackathon setup); one SDK per provider.
**Why:** a forker should not need a paid account or a specific vendor to hear the coach. Every
provider that matters speaks the same chat API, so one small client with `requests` covers them and
drops two SDK dependencies. Nemotron remains one row in the table.

## 2026-12-02 · Settings in config.yaml, secrets in .env

**Chose:** every setting, the coach's included, in `config.yaml`. `.env` holds API keys only.
**Considered:** the coach's own `.env`-based settings from the hackathon build.
**Why:** two places to configure is one too many for a newcomer.

## 2026-12-02 · Third-party agent skills are locked, not committed

**Chose:** commit `skills-lock.json` and the project's own skills in `.claude/skills/`. Restore the
UI/UX skill pack with `npx skills install`.
**Considered:** committing the installed skill folders.
**Why:** they are 38 MB of someone else's work under their own licenses. A lock file is the honest
way to depend on them.

## 2026-10-29 · The engine judges, the AI only words

**Chose:** the coach decides whether to speak from engine numbers alone; the AI gets facts and
returns one sentence.
**Considered:** asking the model to comment on the position.
**Why:** language models invent chess moves. Asked only to rephrase, they have nothing to invent,
and the page can show the exact facts behind every sentence.

## 2026-10-29 · The server draws the e-paper screen

**Chose:** render the whole 800×480 image on the laptop; the ESP32 copies pixels.
**Considered:** drawing text on the ESP32.
**Why:** changing the layout never means reflashing, and the web page can show the exact image.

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
