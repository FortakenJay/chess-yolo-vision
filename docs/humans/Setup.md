# Setup

From a fresh clone to a recorded game. Part 1 needs only a laptop and takes five minutes. Part 2
adds the camera.

| Part | You get | You need |
|---|---|---|
| [1. The engine, no hardware](#1-the-engine-no-hardware) | An engine judging a game in your terminal | A laptop |
| [2. The camera](#2-the-camera) | Your real board, read live and saved as a PGN | An ESP32 camera, about $10 |
| [3. Extras](#3-extras) | Your own engine; a coach | |

## 1. The engine, no hardware

**1.1 Get the code and Python 3.12 or newer.**

```bash
git clone https://github.com/FortakenJay/chess-yolo-vision.git
```

```bash
cd chess-yolo-vision
```

**1.2 Make a virtual environment and turn it on.** Do the second line again in every new terminal.

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

On Windows PowerShell the two lines are `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1`.

**1.3 Install the packages.** This takes a few minutes: the piece detector brings PyTorch with it.

```bash
python -m pip install -r requirements.txt
```

**1.4 Install an engine.** Stockfish is the default judge.

| System | Do this |
|---|---|
| macOS | `brew install stockfish` |
| Linux | `sudo apt install stockfish` |
| Windows | Download it from [stockfishchess.org](https://stockfishchess.org/download/) and put the `.exe` in `engines/bin/` |

Bringing your own engine instead? Skip this and read [Plug in your engine](Plug-in-your-engine.md).

**1.5 Ask the doctor.**

```bash
python run.py doctor
```

```text
  PASS  Python 3.12 or newer    3.14.7
  PASS  camera packages
  PASS  YOLO (promotion piece)  models/pieces.pt
  PASS  engine                  Stockfish 19
  WARN  AI key                  no AI key in .env (...). Only the optional tier 3 needs one
  WARN  camera                  192.168.4.1 doesn't answer. Fine for replay mode; for a live game join its Wi-Fi

Ready. No camera yet? Try: python run.py engine analyse
```

`FAIL` rows stop you; the line says what to fix. The AI key is optional and you can ignore it. The
camera is part 2.

**1.6 Watch the engine judge a game.**

```bash
python run.py engine analyse
```

It walks a bundled 26-move game and prints the evaluation after each move. One move is flagged:
Black's queen steps onto a square where a knight forks it. Pass your own game as
`python run.py engine analyse my_game.pgn`.

## 2. The camera

**2.1 Flash it.** Once.

1. Install the [Arduino IDE](https://www.arduino.cc/en/software) and, in Boards Manager, the **esp32** package.
2. Open `firmware/CameraWebServer/CameraWebServer.ino`. In the Tools menu choose:

   | Setting | Value |
   |---|---|
   | Board | **ESP32 Wrover Module** |
   | PSRAM | **Enabled** |
   | Partition Scheme | **Huge APP (3MB No OTA/1MB SPIFFS)** |
   | Port | the board's USB port |

3. Upload. Open the Serial Monitor at 115200 baud and press the board's reset button:

   ```text
   Hotspot 'ChessCam' started (password 'none')
   Camera Ready! Use 'http://192.168.4.1' to connect
   ```

The camera makes its own Wi-Fi network, `ChessCam`. Campus Wi-Fi such as eduroam does not work: it
wants a username login and blocks devices from talking to each other. Want the laptop to keep its
internet? The camera can join a phone hotspot instead: [Hardware](Hardware.md#network).

**2.2 Mount it above the board, looking down.** Straight overhead is best: at a low angle, tall
pieces hide the squares behind them. The whole board must be in view, edges included. Any normal
board works as long as light and dark squares contrast.

![Fig. 1: what the camera sees. The green outline is the board it found; red is what changed since the last move](../media/fig1-camera.jpg)

**2.3 Check the camera from the laptop.** Join the `ChessCam` network, then:

```bash
python run.py check
```

You should see `Camera set to SVGA 800x600` and `Stream OK`.

**2.4 Play.** Set up the starting position, then:

```bash
python run.py play --start
```

Two windows open. Make a move and take your hand away. A second later the move is read and the
evaluation updates. The game is saved to `exports/` after every move.

![Fig. 2: the Board window. The camera's view flattened to a top-down board, with the engine's evaluation, best move and lines below](../media/fig2-board.jpg)

Every key and how to fix a misread: [Play a game](Play-a-game.md).

## 3. Extras

| I want to | Do |
|---|---|
| Swap Stockfish for my own engine | [Plug in your engine](Plug-in-your-engine.md) |
| Fork this for my club | [Fork guide](Fork-guide.md) |
| Hide the best move while I play | `engine.show_best_moves: false` in `config.yaml` |
| A coach that speaks when I blunder | [Pawnder](https://github.com/FortakenJay/pawnder): this code plus a coach. Or run its coach beside this repo and set `coach.url` |
| Understand how a move is read | [How it works](How-it-works.md) |
| Change a threshold | [Configuration](Configuration.md) |

*Jih et al., 2026*
