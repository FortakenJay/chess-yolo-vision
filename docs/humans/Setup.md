# Setup

From a fresh clone to a coached game. Part 1 needs only a laptop and takes five minutes. Parts 2
to 4 add the AI, the camera and the e-paper screen, one at a time. Stop wherever you have what you
need.

| Part | You get | You need |
|---|---|---|
| [1. The coach, no hardware](#1-the-coach-no-hardware) | The coach judging a demo game in your browser | A laptop |
| [2. A human voice](#2-a-human-voice) | Comments worded by an AI | A free API key |
| [3. The camera](#3-the-camera) | Your real board, read live | An ESP32 camera, about $10 |
| [4. The e-paper screen](#4-the-e-paper-screen) | The coach's words beside the board | A 7.5" e-paper and its driver board |

## 1. The coach, no hardware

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
  PASS  coach packages
  PASS  YOLO (promotion piece)  models/pieces.pt
  PASS  engine                  Stockfish 19
  WARN  AI key                  no AI key in .env (...). The coach still talks, in template sentences
  WARN  camera                  chesscam.local doesn't answer. Fine for replay mode; for a live game join its Wi-Fi

Ready. No camera yet? Try: python run.py coach --replay coach/data/demo2_sicilian.pgn --player black
```

`FAIL` rows stop you; the line says what to fix. The two `WARN` rows are parts 2 and 3.

**1.6 Run the coach on a demo game.**

```bash
python run.py coach --replay coach/data/demo2_sicilian.pgn --player black
```

Open http://localhost:8000. The game plays itself, one move every four seconds. The coach stays
quiet until Black walks into a knight fork.

![Fig. 3: the coach's web page. Left: the board and evaluation. Right: what the coach said, and the recurring weakness from memory](../media/fig3-coach.png)

On the page: **Coaching** picks the side. **Replay demo** starts another of the three demo games
(play all three and memory builds a streak). **Voice** reads the comments aloud.

## 2. A human voice

Two minutes, free. Get a Gemini key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey), then:

```bash
cp .env.example .env
```

Paste the key into `.env` after `GEMINI_API_KEY=` and check it:

```bash
python run.py ai check
```

Restart the coach. The page header now names the AI. Other providers, local models and what the AI
is allowed to say: [Pick your AI](Pick-your-AI.md).

## 3. The camera

![Fig. 7: what connects to what](../media/setup-network.svg)

Everything joins one phone hotspot. The laptop keeps its internet (for the AI) and reaches the
camera on the same network. Campus Wi-Fi such as eduroam does not work: it wants a username login
and blocks devices from talking to each other.

**3.1 Turn on the hotspot.** It must be 2.4 GHz: the ESP32 can't see 5 GHz. On an iPhone:
Settings → Personal Hotspot → **Maximize Compatibility** on.

**3.2 Flash the camera.** Once.

1. Install the [Arduino IDE](https://www.arduino.cc/en/software) and, in Boards Manager, the **esp32** package.
2. Copy `firmware/CameraWebServer/wifi_config.example.h` to `wifi_config.h` in the same folder. Put
   your hotspot's name and password in it. The file is git-ignored.
3. Open `firmware/CameraWebServer/CameraWebServer.ino`. In the Tools menu choose:

   | Setting | Value |
   |---|---|
   | Board | **ESP32 Wrover Module** |
   | PSRAM | **Enabled** |
   | Partition Scheme | **Huge APP (3MB No OTA/1MB SPIFFS)** |
   | Port | the board's USB port |

4. Upload. Open the Serial Monitor at 115200 baud and press the board's reset button:

   ```text
   Joined 'your-hotspot'; also reachable as chesscam.local
   Camera Ready! Use 'http://172.20.10.4' to connect
   ```

Details, other boards and what was changed from the stock sketch: [Hardware](Hardware.md).

**3.3 Mount it above the board, looking down.** Straight overhead is best: at a low angle, tall
pieces hide the squares behind them. The whole board must be in view, edges included. Any normal
board works as long as light and dark squares contrast.

![Fig. 1: what the camera sees. The green outline is the board it found; red is what changed since the last move](../media/fig1-camera.jpg)

**3.4 Check the camera from the laptop.** Join the same hotspot, then:

```bash
python run.py check
```

You should see `Camera set to SVGA 800x600` and `Stream OK`. If `chesscam.local` can't be found, put
the IP from the Serial Monitor in `config.yaml` under `camera.host`.

**3.5 Play.** Set up the starting position. In one terminal:

```bash
python run.py coach
```

In a second terminal:

```bash
python run.py play --start
```

Two windows open. Make a move and take your hand away. A second later the move is read, the
evaluation updates, and the coach hears about it.

![Fig. 2: the Board window. The camera's view flattened to a top-down board, with the engine's evaluation, best move and lines below](../media/fig2-board.jpg)

Every key and how to fix a misread: [Play a game](Play-a-game.md).

## 4. The e-paper screen

Optional. A Waveshare 7.5" e-paper (V2, 800×480) on a Waveshare e-Paper ESP32 Driver Board. The
ribbon cable plugs into the driver board, so there is nothing to solder or wire.

1. In the Arduino IDE's Library Manager install **GxEPD2**.
2. Copy `firmware/EinkCoach/config.example.h` to `config.h`. Fill in the hotspot name and password,
   and `COACH_HOST`: the coach prints the right value when it starts, on a line like
   `E-paper config.h: COACH_HOST "172.20.10.3"`.
3. Open `firmware/EinkCoach/EinkCoach.ino`, choose board **ESP32 Dev Module**, upload.

The screen asks the coach every three seconds whether anything changed, and redraws when it has.

![Fig. 6: the e-paper screen, drawn by the laptop and copied to the panel pixel for pixel](../media/fig6-epaper.png)

Stays blank? Check the driver board's A/B switch for your panel in Waveshare's manual, then
[Troubleshooting](Troubleshooting.md#ai-and-coach).

## What next

| I want to | Read |
|---|---|
| Swap Stockfish for my own engine | [Plug in your engine](Plug-in-your-engine.md) |
| Use another AI, or none | [Pick your AI](Pick-your-AI.md) |
| Fork this for my club | [Fork guide](Fork-guide.md) |
| Understand how a move is read | [How it works](How-it-works.md) |
| Change a threshold | [Configuration](Configuration.md) |

*Jih et al., 2026*
