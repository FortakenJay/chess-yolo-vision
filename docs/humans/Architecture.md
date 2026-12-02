# Architecture

Two packages do the work. One of them is a socket.

![Fig. 3: the pipeline](../media/system.svg)

| Package | Job | Knows about |
|---|---|---|
| [`chessreader/`](../../chessreader) | Finds the board, reads each move, writes the PGN, draws two windows | `engines/` (the evaluation for the Board window), `ai/` (optional tier 3) |
| [`engines/`](../../engines) | **Socket.** One contract; Stockfish, any UCI program or a Python class behind it | nothing |
| [`ai/`](../../ai) | Optional and off. One chat client for an AI tie-break on unsure moves | nothing |

`engines/` and `ai/` import nothing from the rest. That is what makes them swappable, and what lets
either be tested alone.

```mermaid
flowchart LR
  Cam[ESP32 camera]

  subgraph app [python run.py play]
    Stream[stream.py<br/>newest frame]
    Session[session.py<br/>one game, no UI]
    Play[play.py<br/>windows and keys]
    Worker[engine.py<br/>background worker]
    Bridge[coach_bridge.py<br/>optional]
  end

  Engines[[engines/<br/>Stockfish or yours]]
  PGN[(exports/*.pgn)]
  Listener[A listener<br/>e.g. Pawnder]

  Cam -->|JPEG frames| Stream --> Session --> Play
  Session -->|move accepted| PGN
  Session -->|position| Worker --> Engines
  Session -.->|POST /position| Bridge -.-> Listener
```

## The path of one move

1. The player moves a piece and takes their hand away.
2. `stream.FrameGrabber` keeps only the newest frame from the camera.
3. `gating.MotionGate` waits until the board has been still for about a second.
4. `reader.ChangeReader` compares that frame with the frame of the last accepted position.
5. `matcher.MoveMatcher` scores every legal move against the change. No piece recognition.
6. `confirm` decides: clear winner → accept; close → re-read; still close → ask the player.
7. `storage.GameRecord` rewrites the PGN. The move is now part of the game.
8. `engine.EngineWorker` asks the engine for the new evaluation. The Board window updates.
9. If `coach.url` is set, `coach_bridge.CoachBridge` posts the position there and returns at once.

Steps 1 to 7 are explained with the maths in [How it works](How-it-works.md).

## Three rules the design rests on

**The camera never asks the engine which move was played.** Moves are read from pixels and
legality alone. So a blunder is recorded as played, and a weak or broken engine cannot corrupt the
game record.

**The engine is behind one contract.** `analyse(board, time_s, lines)` in, lines out, scored for
White. Everything that wants an engine goes through it, so swapping the engine touches one line of
`config.yaml`.

**Nothing waits on anything slow.** The engine runs on its own thread and only ever analyses the
newest position. The optional listener is posted to from a background thread. A slow engine or a
listener that is down costs a log line, never a missed move.

## Where state lives

| State | Where | Lifetime |
|---|---|---|
| Board position in the camera image | `calib/` | Found again at each game start, followed when the camera shifts |
| The game | `exports/game_*.pgn` | Rewritten after every move |
| Every frame of every game | `sessions/` | Kept for replay testing; about 50 KB per frame |
| Settings | `config.yaml` | Yours |
| An AI key, if you use tier 3 | `.env` | Yours, never committed |

All of these except `config.yaml` are git-ignored.

## The seam for a coach

This repo ends at the record. The one outward seam is `coach.url`: when set, every accepted move
is posted as a FEN (`POST /position`), with `POST /game/new` and `POST /game/end` around the game.
[Pawnder](https://github.com/FortakenJay/pawnder) is the listener built for it: this same code plus
a `coach/` folder. `chessreader` checks whether a `coach/` folder exists and only then offers the
`coach` command, so the two repos share these files unchanged.

## The seam to LEAK

[LEAK](https://chess.jihbinluo.com) is the training site: it studies a player's games and drills
their weak spots. `chessreader/leak.py` only builds links to it. With `leak.username` set, the end
of a game logs LEAK's Board games page (`/import/<you>`), where the saved PGN file is analysed and
stored with the player's Chess.com games. Nothing is sent from here; with no username there are no
links.

## Find your way

- By file: [`docs/llm/FILEMAP.md`](../llm/FILEMAP.md).
- By connection: `graphify-out/graph.html`, or [`GRAPH_REPORT.md`](../../graphify-out/GRAPH_REPORT.md) for
  the most connected classes (`GameSession`, `Calibration`, `Settings`).
- By tooling and tests: [Development](Development.md).

*Jih et al., 2026*
