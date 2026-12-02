# Architecture

Four packages, one job each. Two of them are sockets.

![Fig. 4: the pipeline](../media/system.svg)

| Package | Job | Knows about |
|---|---|---|
| [`chessreader/`](../../chessreader) | The camera half. Finds the board, reads each move, writes the PGN, draws two windows | `engines/` (eval for the Board window), `ai/` (optional tier 3), the coach over HTTP |
| [`engines/`](../../engines) | **Socket.** One contract; Stockfish, any UCI program or a Python class behind it | nothing |
| [`ai/`](../../ai) | **Socket.** One chat client; a table of providers behind it | nothing |
| [`coach/`](../../coach) | The coach half. Judges with the engine, decides whether to speak, words it with the AI, remembers, serves the page and the e-paper image | `engines/`, `ai/`, `chessreader/settings.py` and the opening book |

`engines/` and `ai/` import nothing from the rest. That is what makes them swappable, and what lets
either be tested alone.

## Two processes

The camera and the coach run as separate programs and talk over HTTP. Either works without the
other: the camera alone still gives you the Board window and a PGN, and the coach alone can be fed
a recorded game or any other source of positions.

```mermaid
flowchart LR
  subgraph hw [Hardware]
    Cam[ESP32 camera]
    Eink[E-paper ESP32]
  end

  subgraph p1 [python run.py play]
    Stream[stream.py<br/>newest frame]
    Session[session.py<br/>one game, no UI]
    Play[play.py<br/>windows and keys]
    Worker[engine.py<br/>background worker]
    Bridge[coach_bridge.py]
  end

  subgraph sockets [Sockets]
    Engines[[engines/<br/>Stockfish or yours]]
    AI[[ai/<br/>Gemini or any key]]
  end

  subgraph p2 [python run.py coach]
    Server[server.py]
    Service[service.py]
    Judge[judge.py]
    Coach[coach.py]
    Memory[(coach.db)]
    Display[display.py]
  end

  Cam -->|JPEG frames| Stream --> Session --> Play
  Session -->|position| Worker --> Engines
  Session -->|move accepted| Bridge -->|POST /position| Server --> Service
  Service --> Judge --> Engines
  Service --> Coach --> AI
  Service --> Memory
  Service --> Display -->|GET /display.bmp| Eink
  Server -->|web page| Browser[Browser]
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
9. `coach_bridge.CoachBridge` posts the position to the coach and returns at once.
10. `coach.game.GameState` works out which legal move leads to that position.
11. `coach.judge.Judge` asks the engine: evaluation before, after, the best move, the reply.
12. `coach.coach.Coach` compares the numbers with its thresholds. Usually: silence.
13. On a mistake, `coach.motifs` names the tactic and `coach.memory` adds the streak.
14. `ai.ChatClient` turns those facts into one sentence, or a template does.
15. `coach.display` redraws the e-paper image; the ESP32 fetches it on its next poll.

Steps 1 to 7 are explained with the maths in [How it works](How-it-works.md).

## Three rules the design rests on

**The camera never asks the engine which move was played.** Moves are read from pixels and
legality alone. So a blunder is recorded as played, and a weak or broken engine cannot corrupt the
game record.

**The engine judges, the AI words.** Every verdict is the engine's number against a threshold. The
AI receives finished facts and returns a sentence. It is never asked whether a move was good.

**Nothing waits on the network.** The coach bridge, the engine worker and the AI call all run off
the camera's loop. A coach that is down, a slow engine or a rate-limited AI costs a log line, never
a missed move.

## Where state lives

| State | Where | Lifetime |
|---|---|---|
| Board position in the camera image | `calib/` | Found again at each game start, followed when the camera shifts |
| The game | `exports/game_*.pgn` | Rewritten after every move |
| Every frame of every game | `sessions/` | Kept for replay testing; about 50 KB per frame |
| The coach's memory | `coach.db` | Across games, until you delete it |
| Settings | `config.yaml` | Yours |
| The AI key | `.env` | Yours, never committed |

All of these except `config.yaml` are git-ignored.

## Find your way

- By file: [`docs/llm/FILEMAP.md`](../llm/FILEMAP.md).
- By connection: `graphify-out/graph.html`, or [`GRAPH_REPORT.md`](../../graphify-out/GRAPH_REPORT.md) for
  the most connected classes (`GameSession`, `Calibration`, `Settings`, `CoachService`).
- By tooling and tests: [Development](Development.md).

*Jih et al., 2026*
