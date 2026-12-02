# Chess YOLO Vision

**A camera that watches a real chess board, and a coach that speaks up when it matters.**

*Jih et al., 2026*

I built this because over-the-board players get nothing. Online, every game is analysed the second
it ends. On a real board you find out a week later, or never. So a $10 camera watches the board.
An engine judges each move. A coach says one sentence when you blunder.

| | |
|---|---|
| ![Fig. 1: what the camera sees. Green is the board it found, red is what changed since the last move](docs/media/fig1-camera.jpg) | ![Fig. 2: the Board window. The same frame flattened, with the engine's evaluation, best move and lines](docs/media/fig2-board.jpg) |
| *Fig. 1: what the camera sees.* | *Fig. 2: what the computer makes of it.* |

![Fig. 3: the coach's web page, a move after Black walked into a knight fork for the third game in a row](docs/media/fig3-coach.png)

*Fig. 3: the coach, one move after a blunder.*

## Abstract

- **It reads moves without recognising pieces.** No markers, no special board. It compares the
  board before and after and picks the one legal move that explains the change. Unsure moves are
  re-read, then asked of you. The engine never decides which move was played, so a blunder is
  recorded as played.
- **The engine is a socket.** Stockfish judges by default. Any UCI program plugs in with two lines
  of config. An engine you wrote in Python plugs in by filling one function.
- **The AI only words.** The engine's numbers decide whether the coach speaks. An AI turns those
  facts into a sentence. A free Gemini key works, so does any other provider, so does none.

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
[stockfishchess.org](https://stockfishchess.org/download/) dropped into `engines/bin/`), then ask
the doctor and start the coach on a demo game:

```bash
python run.py doctor
```

```bash
python run.py coach --replay coach/data/demo2_sicilian.pgn --player black
```

Open http://localhost:8000. The game plays itself and the coach stays quiet until it shouldn't.
The full walk, camera and e-paper included, with pictures: **[Setup](docs/humans/Setup.md)**.

## Method

![Fig. 4: the pipeline. Dashed boxes are sockets](docs/media/system.svg)

| Folder | Job |
|---|---|
| [`chessreader/`](chessreader) | **Reads.** Finds the board, waits until it is still, scores every legal move against what changed, writes the PGN |
| [`engines/`](engines) | **Judges.** One contract. Stockfish, any UCI program, or your Python class behind it |
| [`coach/`](coach) | **Explains.** Asks the engine, names the tactic, remembers your habits, speaks only on a mistake or a threat |
| [`ai/`](ai) | **Words it.** One client for Gemini, Groq, OpenRouter, OpenAI, Anthropic, Nebius, Ollama or your own server |
| [`firmware/`](firmware) | The two ESP32 sketches: the camera and the e-paper screen |

How a move is read from pixels, with the maths: [How it works](docs/humans/How-it-works.md).
The four packages and the path of one move: [Architecture](docs/humans/Architecture.md).

## Plug in your engine

![Fig. 5: three ways in, one socket](docs/media/engine-socket.svg)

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

Then check it against the contract. Thirteen checks, and the app works when they pass:

```bash
python run.py engine check
```

Have a compiled engine that speaks UCI? No Python at all: `kind: uci` and `path: engines/bin/yours`.
The manual, with all four routes: **[Plug in your engine](docs/humans/Plug-in-your-engine.md)**.

## Pick your AI

The coach works with no key: it speaks in template sentences. For a human voice, get a free key at
[aistudio.google.com/apikey](https://aistudio.google.com/apikey), then:

```bash
cp .env.example .env
```

Paste the key after `GEMINI_API_KEY=` and test it:

```bash
python run.py ai check
```

Any other provider works the same way: paste its key instead. The AI never judges a move. It gets
the engine's facts and one instruction, say it in one sentence, and the web page shows those facts
beside every comment. More: **[Pick your AI](docs/humans/Pick-your-AI.md)**.

## On a real board

| Part | Used here |
|---|---|
| Camera | Freenove ESP32-WROVER CAM (OV2640), about $10, mounted above the board |
| Board and pieces | Any normal set with contrasting squares |
| Network | One phone hotspot that the camera and the laptop both join |
| E-paper screen, optional | Waveshare 7.5" V2 on its ESP32 driver board |

Two terminals:

```bash
python run.py coach
```

```bash
python run.py play --start
```

Flashing, mounting and the network: [Setup](docs/humans/Setup.md) and [Hardware](docs/humans/Hardware.md).
Every key and how to fix a misread: [Play a game](docs/humans/Play-a-game.md).

![Fig. 6: the e-paper screen beside the board, drawn by the laptop](docs/media/fig6-epaper.png)

## Results

Measured, with the conditions. Details and dates: [Testing](docs/humans/Testing.md).

| What | Result |
|---|---|
| Real games recorded and replayed: 5 sessions, up to 20 plies, 2 with takebacks by hand | Board state right on every still frame (0 wrong of 290, 298, 627, 878 and 83). **0 wrong accepts** |
| Synthetic 16-move game at about 1 frame per second | 16 of 16 read, 94% without asking |
| The 2026-12-02 refactor (engine socket, AI socket, coach merged in) | All 12 recorded sessions replay byte-identical to the code before it |
| The example home-made engine, judging the demo games through the coach | Finds the same knight fork Stockfish does |
| Test suite | 115 tests; no camera, key or network needed |

## Limitations

- **The camera is slow.** 0.4 to 5 frames a second, with stalls. The ESP32 is the bottleneck. It
  delays when a move is read; it does not cause wrong moves.
- **A hand near the board means a question.** Nothing is accepted automatically while a hand or
  sleeve rests on or beside the board.
- **A big bump needs a key press.** Small camera sways are followed. A jump, or the board covered
  while it moves, needs **C** to recalibrate.
- **Under-promotion is weak.** The YOLO model reads this set poorly. The default is a queen; fix it
  with **Z** then **T**.
- **A weak engine is a weak coach.** The coach believes whatever engine you plug in.
- **The AI path is tested against canned responses.** Each provider's live behaviour is checked by
  you, with `python run.py ai check`.
- **No post-game review yet.** The plumbing is there and nothing writes it.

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
| The two sockets | [Plug in your engine](docs/humans/Plug-in-your-engine.md) · [Pick your AI](docs/humans/Pick-your-AI.md) |
| Using it | [Play a game](docs/humans/Play-a-game.md) · [The coach](docs/humans/The-coach.md) · [Configuration](docs/humans/Configuration.md) |
| Understanding it | [How it works](docs/humans/How-it-works.md) · [Architecture](docs/humans/Architecture.md) · [Decision log](docs/humans/Decision-log.md) |
| Changing it | [Fork guide](docs/humans/Fork-guide.md) · [Development](docs/humans/Development.md) · [Testing](docs/humans/Testing.md) |
| The story | [Series log](docs/humans/Series-log.md): the build as episodes, each bug with its fix |

Coding agents start at [`AGENTS.md`](AGENTS.md). The code graph is in
[`graphify-out/`](graphify-out/GRAPH_REPORT.md); open `graphify-out/graph.html` to click through it.

## Cite

```bibtex
@software{jih2026chessyolovision,
  author = {Jih et al.},
  title  = {Chess YOLO Vision: a camera that watches a real chess board, and a coach that speaks up when it matters},
  year   = {2026},
  url    = {https://github.com/FortakenJay/chess-yolo-vision}
}
```

The coach began as *Pawnder*, built at a hackathon on NVIDIA Nemotron. Stockfish is the default
judge and python-chess does the rules.

## License

[MIT](LICENSE).

*Jih et al., 2026*
