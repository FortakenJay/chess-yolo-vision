---
name: plug-in-engine
description: Integrates, writes or debugs a chess engine for this project: a Python class in engines/my_engine.py, a UCI program, or a new built-in engine. Use when the user wants to swap Stockfish for their own engine, when `python run.py engine check` fails, or when the eval bar or `engine analyse` behaves oddly with a home-made engine.
---

# Plug in an engine

The engine is a socket. Everything that needs an engine goes through `engines/base.py`:

```
Engine.analyse(board: chess.Board, time_s: float, lines: int = 1) -> list[Line]   # best first
Line(pv=[chess.Move, ...], cp=int|None, mate=int|None, wdl=None, depth=None)      # scores for WHITE
```

Consumers, none of which knows which engine answered: `chessreader/engine.py` (Board window, background
thread) and `chessreader/doctor.py` (`engine check`, `engine analyse`). In Pawnder, `coach/judge.py` too.

## Pick the route

| The user has | Do |
|---|---|
| An evaluation idea | Edit `evaluate()` in `engines/my_engine.py` (subclass of `ExampleEngine`). Returns centipawns **for the side to move** |
| Their own Python search | Change the base class to `Engine`, implement `analyse`. Build results with `Line.for_side_to_move(board, pv, cp=..., mate=...)` |
| A UCI binary | No code. `config.yaml`: `engine.kind: uci`, `engine.path: engines/bin/<name>` |
| A non-UCI binary | Port the loop in `tests/data/tiny_uci_engine.py`, or wrap it with `subprocess` inside `analyse` (start in `__init__`, stop in `close()`) |

Config for a Python engine: `engine.kind: python`, `engine.plugin: engines.my_engine:MyEngine`.

## The loop

1. Make the change in `engines/my_engine.py` only. Do not edit `chessreader/` to make an engine fit:
   fix the engine, or the adapter in `engines/`.
2. `python run.py engine check` — 13 checks. Required ones must pass.
3. `python -m pytest tests/test_engines.py -q`
4. See it judge: `python run.py engine analyse` walks a bundled game move by move and flags what
   the engine thinks were mistakes. Compare with Stockfish's run of the same game.

## What the failures mean

| `engine check` says | Cause | Fix |
|---|---|---|
| `score sign: ... Black to move` FAIL | Scores are from the mover's side | `Line.for_side_to_move(...)` |
| `its moves are legal` FAIL | `pv` built on a board that was mutated, or strings instead of `chess.Move` | Search on `board.copy()`; return `chess.Move` objects |
| `leaves the board as it found it` FAIL | A `push` without its `pop` (often on an early return or exception) | Work on a copy |
| `respects the time budget` WARN | No clock check in the loop | Compare `time.monotonic()` with a deadline every few hundred nodes |
| `reports it as mate=±1` WARN | Mate returned as a big `cp` | Set `mate=` instead of `cp=` |
| `several lines when asked` WARN | One line returned | Fine. The Board window shows one line |

## Rules

- Scores cross the socket from White's point of view. Always.
- An engine must return at least one line with a legal first move, and must not raise. A plugin that
  raises turns analysis off for that position; it never stops a game.
- The engine never decides which move was played. That is the camera's job (`chessreader/confirm.py`).
- New built-in engine? Add the module under `engines/`, load it through `engines/loader.py`, and add
  it to the parametrized contract test in `tests/test_engines.py`.
- After changing the contract itself (`engines/base.py`), update `docs/humans/Plug-in-your-engine.md`,
  `docs/llm/_engines.md` and `docs/media/engine-socket.svg` in the same change.

Manual for people: `docs/humans/Plug-in-your-engine.md`.
