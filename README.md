# Chess YOLO Vision

**A camera that watches a real chess board and writes down the game. Bring your own engine.**

*Jih et al., 2026*

I built this because a real board keeps no record. Online, every move is saved and judged. Over the
board, the game is gone when the pieces go back in the box. So a $10 camera watches the board. It
reads each move, saves the game, and shows what an engine thinks. That engine can be yours.

| | |
|---|---|
| ![Fig. 1: what the camera sees. Green is the board it found, red is what changed since the last move](docs/media/fig1-camera.jpg) | ![Fig. 2: the Board window. The same frame flattened, with the engine's evaluation, best move and lines](docs/media/fig2-board.jpg) |
| *Fig. 1: what the camera sees.* | *Fig. 2: what the computer makes of it.* |

## Abstract

- **It reads moves without recognising pieces.** No markers, no special board. It compares the
  board before and after and picks the one legal move that explains the change. Unsure moves are
  re-read, then asked of you. The engine never decides which move was played, so a blunder is
  recorded as played.
- **The engine is a socket.** Stockfish judges by default. Any UCI program plugs in with two lines
  of config. An engine you wrote in Python plugs in by filling one function.
- **It stops at the record.** A PGN, a live evaluation, and every move offered over HTTP to whatever
  wants to listen. A coach that talks is a separate project, [Pawnder](https://github.com/FortakenJay/pawnder),
  built on top of this one.

## Try it in five minutes

No camera needed. Python 3.12 or newer.

```bash
git clone https://github.com/FortakenJay/chess-yolo-vision.git
```

```bash
cd chess-yolo-vision
```

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
```

Install Stockfish (`brew install stockfish`, `sudo apt install stockfish`, or the `.exe` from
[stockfishchess.org](https://stockfishchess.org/download/) dropped into `engines/bin/`). Then ask
the doctor, and watch the engine judge a game:

```bash
python run.py doctor
```

```bash
python run.py engine analyse
```

```text
Stockfish 19 judges demo_fork.pgn (0.3s a move). Evals are for White.

  ...
  8... Be6      +0.21
  9. Nd5        +0.25
  9... Qc8?     +2.58   lost 2.3; it wanted Nbd7
  10. Nb6       +2.82
  ...

26 moves, 1 flagged (? lost 1.5 pawns or more, ?? lost 3 or more).
```

The full walk, camera included, with pictures: **[Setup](docs/humans/Setup.md)**.

## Method

![Fig. 3: the pipeline. The green dashed box is a socket](docs/media/system.svg)

| Folder | Job |
|---|---|
| [`chessreader/`](chessreader) | **Reads.** Finds the board, waits until it is still, scores every legal move against what changed, writes the PGN, draws the two windows |
| [`engines/`](engines) | **Judges.** One contract. Stockfish, any UCI program, or your Python class behind it |
| [`firmware/`](firmware) | The ESP32 camera sketch |
| [`ai/`](ai) | Optional and off: lets an AI break a tie when the camera is unsure between two moves |

How a move is read from pixels, with the maths: [How it works](docs/humans/How-it-works.md).
The packages and the path of one move: [Architecture](docs/humans/Architecture.md).

## Plug in your engine

![Fig. 4: three ways in, one socket](docs/media/engine-socket.svg)

The app asks an engine one question: here is a position and a time budget, what are your best
lines? Open [`engines/my_engine.py`](engines/my_engine.py). It already runs. Make it yours:

```python
class MyEngine(ExampleEngine):
    name = "MyEngine 0.1"

    def evaluate(self, board: chess.Board) -> int:
        """Who is winning, in centipawns (100 = one pawn), FOR THE SIDE TO MOVE."""
        score = 0
        for piece in board.piece_map().values():
            value = PIECE_VALUE[piece.piece_type]
            score += value if piece.color == board.turn else -value
        return score
```

Turn it on in [`config.yaml`](config.yaml):

```yaml
engine:
  kind: python                        # stockfish | uci | python
  plugin: engines.my_engine:MyEngine
```

Check it against the contract, then watch it judge the same game Stockfish did:

```bash
python run.py engine check
```

```bash
python run.py engine analyse
```

Have a compiled engine that speaks UCI? No Python at all: `kind: uci` and `path: engines/bin/yours`.
The manual, with all four routes: **[Plug in your engine](docs/humans/Plug-in-your-engine.md)**.

## On a real board

| Part | Used here |
|---|---|
| Camera | Freenove ESP32-WROVER CAM (OV2640), about $10, mounted above the board |
| Board and pieces | Any normal set with contrasting squares |
| Computer | Windows, macOS or Linux. No GPU |

```bash
python run.py play --start
```

Two windows open. Make a move and take your hand away. A second later the move is read, the PGN is
saved and the evaluation updates. Flashing and mounting: [Setup](docs/humans/Setup.md) and
[Hardware](docs/humans/Hardware.md). Every key and how to fix a misread: [Play a game](docs/humans/Play-a-game.md).

## Results

Measured, with the conditions. Details and dates: [Testing](docs/humans/Testing.md).

| What | Result |
|---|---|
| Real games recorded and replayed: 5 sessions, up to 20 plies, 2 with takebacks by hand | Board state right on every still frame (0 wrong of 290, 298, 627, 878 and 83). **0 wrong accepts** |
| Synthetic 16-move game at about 1 frame per second | 16 of 16 read, 94% without asking |
| The 2026-12-02 refactor that added the engine socket | All 12 recorded sessions replay byte-identical to the code before it |
| The example home-made engine on the bundled game | Flags the same blunder Stockfish does (9... Qc8) |
| Test suite | 105 tests; no camera, key or network needed |

## Limitations

- **The camera is slow.** 0.4 to 5 frames a second, with stalls. The ESP32 is the bottleneck. It
  delays when a move is read; it does not cause wrong moves.
- **A hand near the board means a question.** Nothing is accepted automatically while a hand or
  sleeve rests on or beside the board.
- **A big bump needs a key press.** Small camera sways are followed. A jump, or the board covered
  while it moves, needs **C** to recalibrate.
- **Under-promotion is weak.** The YOLO model reads this set poorly. The default is a queen; fix it
  with **Z** then **T**.
- **It shows numbers, it does not explain them.** An evaluation and a best move, no words. For a
  coach that speaks, see Pawnder below.

## Three projects, one loop

| Project | Job | Link to the next |
|---|---|---|
| **Chess YOLO Vision** (this one) | The eyes. The camera reads the game; an engine you can swap shows its evaluation; a PGN comes out | Posts each move to a coach (`coach.url`). After a game, the log names LEAK's Board games page, which adds the saved PGN to your library (`leak.username`) |
| [Pawnder](https://github.com/FortakenJay/pawnder) | The voice. This same code plus a coach that speaks up when you blunder and remembers what you keep missing | Its page links the weakness you keep repeating to LEAK's drill for that tactic |
| [LEAK](https://chess.jihbinluo.com) | The trainer. Finds where a player's rating leaks across their games, then drills those positions | Its Board games page analyses the camera's PGN files and stores them next to your Chess.com games, so board games count in your diagnosis and drills |

The club plays on a real board. The camera writes the game down. The coach says the one thing that
mattered. LEAK turns the pattern into practice.

Pawnder contains these same `chessreader/`, `engines/` and `ai/` folders, file for file, and adds a
`coach/` folder. An engine that plugs in here plugs in there unchanged.

## Fork it

MIT licensed. If you are forking this for a club, the [Fork guide](docs/humans/Fork-guide.md) has
the map, what to make your own and what you can delete. Three things keep a fork healthy:

- Your engine lives in `engines/my_engine.py`, your settings in `config.yaml`. Stay there and
  merging from upstream stays quiet.
- CI runs `engine check` on your engine at every push.
- `python run.py doctor` tells a new member what their laptop is missing.

## The wiki

Start at **[docs/Home.md](docs/Home.md)**.

| For | Read |
|---|---|
| Getting it running | [Setup](docs/humans/Setup.md) · [Hardware](docs/humans/Hardware.md) · [Troubleshooting](docs/humans/Troubleshooting.md) |
| Your engine | [Plug in your engine](docs/humans/Plug-in-your-engine.md) |
| Using it | [Play a game](docs/humans/Play-a-game.md) · [Configuration](docs/humans/Configuration.md) |
| Understanding it | [How it works](docs/humans/How-it-works.md) · [Architecture](docs/humans/Architecture.md) · [Decision log](docs/humans/Decision-log.md) |
| Changing it | [Fork guide](docs/humans/Fork-guide.md) · [Development](docs/humans/Development.md) · [Testing](docs/humans/Testing.md) |
| The story | [Series log](docs/humans/Series-log.md): the build as episodes, each bug with its fix |

Coding agents start at [`AGENTS.md`](AGENTS.md). The code graph is in
[`graphify-out/`](graphify-out/GRAPH_REPORT.md); open `graphify-out/graph.html` to click through it.

## Cite

```bibtex
@software{jih2026chessyolovision,
  author = {Jih et al.},
  title  = {Chess YOLO Vision: a camera that watches a real chess board and writes down the game},
  year   = {2026},
  url    = {https://github.com/FortakenJay/chess-yolo-vision}
}
```

Stockfish is the default judge and python-chess does the rules.

## License

[MIT](LICENSE).

*Jih et al., 2026*
