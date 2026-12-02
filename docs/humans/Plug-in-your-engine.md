# Plug in your engine

Stockfish judges the moves by default. You wrote your own engine and want it in that seat. This
page gets it there. Plan on ten minutes for a UCI program and one evening for a Python engine.

![Fig. 5: three ways in, one socket](../media/engine-socket.svg)

The app asks an engine one question: *here is a position and a time budget, what are your best
lines?* Anything that answers it plugs in. The Board window and `engine analyse` both read from
the same socket, and neither knows which engine answered.

## Pick your route

| You have | Route | You touch |
|---|---|---|
| An idea for an evaluation function | [A](#route-a-one-function) | one function in `engines/my_engine.py` |
| Your own search, in Python | [B](#route-b-your-own-search) | one method in `engines/my_engine.py` |
| A compiled engine that speaks UCI (C++, Rust, Java, ...) | [C](#route-c-a-uci-program) | two lines of `config.yaml` |
| A compiled engine that doesn't speak UCI yet | [D](#route-d-a-program-that-is-not-uci) | a small wrapper |

Not sure the socket works at all? Try the example engine first. It is a complete man-made engine
in one file, and it runs out of the box:

```yaml
# config.yaml
engine:
  kind: python
  plugin: engines.example_engine:ExampleEngine
```

```bash
python run.py engine check
```

```bash
python run.py engine analyse
```

```text
Woodpusher (example engine) judges demo_fork.pgn (0.3s a move). Evals are for White.

  ...
  9. Nd5        -1.16
  9... Qc8??    +3.39   lost 4.5; it wanted Nxe4
  10. Nb6       +3.39
  ...
```

The first line names the engine that is judging. Stockfish flags the same move.

## Route A: one function

Open [`engines/my_engine.py`](../../engines/my_engine.py). It is a working engine already. The search
(alpha-beta, a few moves deep) is borrowed from the example. Your part is `evaluate`:

```python
class MyEngine(ExampleEngine):
    name = "MyEngine 0.1"  # shown by engine analyse and in the logs
    max_depth = 5  # plies to look ahead at most; the clock usually stops it sooner

    def evaluate(self, board: chess.Board) -> int:
        """Who is winning, in centipawns (100 = one pawn), FOR THE SIDE TO MOVE."""
        score = 0
        for piece in board.piece_map().values():
            value = PIECE_VALUE[piece.piece_type]
            score += value if piece.color == board.turn else -value
        return score
```

That starter only counts material. Replace the body with your ideas: king safety, passed pawns,
mobility, a table you tuned. Return a positive number when the player whose turn it is stands
better. Then turn it on:

```yaml
# config.yaml
engine:
  kind: python
  plugin: engines.my_engine:MyEngine
```

`board` is a [python-chess](https://python-chess.readthedocs.io) board. The calls you will use most:
`board.piece_map()`, `board.turn`, `board.legal_moves`, `board.is_check()`, `board.attackers(color, square)`,
`board.push(move)` and `board.pop()`.

## Route B: your own search

Same file, other base class. The whole contract is one method:

```python
import chess
from .base import Engine, Line


class MyEngine(Engine):
    name = "MyEngine 0.1"

    def analyse(self, board: chess.Board, time_s: float, lines: int = 1) -> list[Line]:
        move = next(iter(board.legal_moves))  # your search picks this
        score_for_mover = 0  # your evaluation, in centipawns
        return [Line.for_side_to_move(board, [move], cp=score_for_mover)]
```

That engine plays the first legal move and calls every position equal. It is useless at chess and
it passes the contract, so it is the skeleton to grow from.

The rules of the socket, from [`engines/base.py`](../../engines/base.py):

1. **Return at least one `Line`.** Its `pv` is the line of moves; `pv[0]` is the move to play and
   must be legal. More moves in `pv` show as the line in the Board window.
2. **Scores are from White's side.** `cp=+150` means White is a pawn and a half up, whoever is to
   move. Most searches score for the side to move instead. `Line.for_side_to_move(board, pv, cp=...)`
   converts, so use it and never think about the sign again.
3. **Mates go in `mate`, not `cp`.** `mate=2` (via `for_side_to_move`) means the mover mates in two
   moves. The Board window shows it as `M2`.
4. **Leave the board as you found it.** Push and pop in pairs, or search on `board.copy()`.
5. **Respect `time_s`.** Return in about that many seconds. Check the clock inside your loop.
6. **`lines`** is how many lines the Board window would like. Returning one is fine.

You are never called on a finished game, and never from two threads at once.

Read [`engines/example_engine.py`](../../engines/example_engine.py) for a full version: iterative
deepening, alpha-beta, a quiescence search, mate scores turned into `mate=`, and a deadline check.
It is about 150 lines with comments.

## Route C: a UCI program

If your engine answers `uci`, `isready`, `position` and `go` on standard input, you need no Python.

1. Put the program somewhere in the project. `engines/bin/` is git-ignored, so binaries stay out of
   your commits.
2. Point the config at it:

```yaml
# config.yaml
engine:
  kind: uci
  path: engines/bin/my_engine        # Windows: engines/bin/my_engine.exe
  options: {}                        # your own UCI options, e.g. {Hash: 64}
```

A young engine often has no `Threads`, `MultiPV` or `UCI_ShowWDL` option. That is fine: the app
only sets options your engine announces, and asks for one line when there is no `MultiPV`.

Test it by hand first. Run the program in a terminal and type:

```text
uci
isready
position startpos moves e2e4
go movetime 300
```

You should see `uciok`, `readyok`, some `info ... score cp ... pv ...` lines and a `bestmove`.
The `info` line with `score` and `pv` is what the app reads; an engine that prints only `bestmove`
plays but shows no evaluation.

## Route D: a program that is not UCI

Two ways, both small.

- **Teach it UCI.** The protocol is about six commands. [`tests/data/tiny_uci_engine.py`](../../tests/data/tiny_uci_engine.py)
  is a complete UCI engine in 25 lines; port its loop to your language. Then use route C.
- **Wrap it.** Use route B and call your program from `analyse` with `subprocess`. Start the process
  once in `__init__`, talk to it in `analyse`, and stop it in `close()`.

## Check it

```bash
python run.py engine check
```

```text
config.yaml asks for: python plugin engines.my_engine:MyEngine
Engine: MyEngine 0.1

  PASS  returns an answer                            1 line(s) in 0.31s
  PASS  its moves are legal
  PASS  leaves the board as it found it
  PASS  respects the time budget                     asked for 0.3s, took 0.31s
  PASS  score sign: White a queen up, White to move
  PASS  score sign: White a queen up, Black to move
  PASS  score sign: Black a queen up, White to move
  PASS  score sign: Black a queen up, Black to move
  PASS  mate in one for White
  PASS  reports it as mate=+1
  PASS  mate in one for Black
  PASS  reports it as mate=-1
  PASS  several lines when asked                     3 of 3 lines

It plugs in. Every check passed.
```

Thirteen checks, each a position with an answer no sane engine gets wrong. `FAIL` rows must be
fixed before a game. `WARN` rows mean the app works and that part will be rougher (one line instead
of three, a mate shown as a big number). The checks live in [`engines/check.py`](../../engines/check.py).

The one that catches most new engines is the **score sign** block. If "White a queen up, Black to
move" fails, your scores are from the mover's side. Use `Line.for_side_to_move`.

## See it judge a game

No camera needed. Your engine walks a game and prints what it thinks after every move:

```bash
python run.py engine analyse
```

```bash
python run.py engine analyse my_game.pgn --time 1.0
```

A `?` marks a move that lost 1.5 pawns or more by your engine's own count, `??` three or more, with
the move it wanted instead. Run it with Stockfish, then with yours, and compare. That is the
fastest way to see what your evaluation gets wrong.

With the camera, nothing else changes: `python run.py play --start` shows your engine's evaluation
and best move in the Board window.

![Fig. 2: the Board window. The big number, the best move and the two lines come from the engine](../media/fig2-board.jpg)

## What the engine is used for, and what it is not

| Used for | Not used for |
|---|---|
| The eval bar, best move and lines in the Board window | Deciding which move was played. The camera does that from pixels alone, so a blunder is recorded as played |
| `engine analyse`: a game judged move by move | Anything in the PGN. The record does not depend on the engine |

One setting to tune for a slower engine: `engine.think_time_s` (default 0.5 seconds per position).

**Want your engine to explain itself in words?** [Pawnder](https://github.com/FortakenJay/pawnder)
is this code plus a coach. It contains this same `engines/` folder, so an engine that plugs in here
plugs in there unchanged, and the coach then speaks from your engine's verdicts.

## Keep it honest in CI

The **Engine contract** job in [`ci.yml`](../../.github/workflows/ci.yml) runs `engine check` on
`engines/my_engine.py` at every push. If a change breaks the contract, the push goes red before
anyone sits down at a board. `tests/test_engines.py` holds the same checks as unit tests.

## Where things are

| File | What it is |
|---|---|
| [`engines/base.py`](../../engines/base.py) | The contract: `Engine`, `Line`. One page |
| [`engines/my_engine.py`](../../engines/my_engine.py) | **Yours.** The file you edit |
| [`engines/example_engine.py`](../../engines/example_engine.py) | Woodpusher, a full engine to read |
| [`engines/uci.py`](../../engines/uci.py) | Runs any UCI program; finds Stockfish |
| [`engines/loader.py`](../../engines/loader.py) | Turns `config.yaml` into an engine |
| [`engines/check.py`](../../engines/check.py) | The 13 contract checks |
| [`chessreader/engine.py`](../../chessreader/engine.py) | Board window side: a background thread around the socket |
| [`chessreader/doctor.py`](../../chessreader/doctor.py) | `engine check` and `engine analyse` on the command line |

Stuck? [Troubleshooting](Troubleshooting.md#engine) lists the messages and their fixes.

*Jih et al., 2026*
