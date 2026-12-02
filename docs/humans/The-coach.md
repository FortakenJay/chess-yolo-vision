# The coach

Pawnder is the coach. It watches the game through the camera's eyes, stays quiet on normal moves,
and says one sentence when it matters. This page is how to run it and what it exposes.

![Fig. 3: the coach's web page](../media/fig3-coach.png)

## Run it

With the camera, in two terminals:

```bash
python run.py coach
```

```bash
python run.py play --start
```

Without the camera, on a demo game:

```bash
python run.py coach --replay coach/data/demo2_sicilian.pgn --player black
```

Then open http://localhost:8000.

| Option | Default | Meaning |
|---|---|---|
| `--port` | `8000` | Port for the web page, the camera's posts and the e-paper's polls |
| `--host` | `0.0.0.0` | So the e-paper ESP32 can reach it on the hotspot. `127.0.0.1` keeps it to this laptop |
| `--replay <pgn>` | | Feed this game's positions on a timer, as the camera would |
| `--interval` | `4.0` | Seconds between replayed moves |
| `--noise` | `0.0` | Chance of a made-up misread before each move, to show they are ignored |
| `--player` | `config.yaml` | `white`, `black` or `both` |

Three demo games ship in `coach/data/`. In each, Black falls for a knight fork, so playing all
three shows memory at work: *3rd game in a row with knight forks*. Coach Black for them.

To feed a server that is already running (this goes through the same HTTP endpoint the camera uses):

```bash
python -m coach replay coach/data/demo3_queens_gambit.pgn --url http://localhost:8000 --interval 2 --noise 0.1
```

## What is on the page

| Part | Shows |
|---|---|
| Header | Which engine judges and which AI explains. **Coaching** White / Black / Both. **Replay demo**. **End game**. **Voice** (the browser reads comments aloud) |
| Board | The position as the coach has it, last move tinted, flipped when coaching Black. Eval bar, eval number, opening name, eval graph |
| The big line | The coach's latest sentence |
| Recurring weakness | The tactic you keep falling for, from memory. Under it, how many camera misreads were ignored |
| Coach feed | Every comment, newest first. Each has an **Engine facts sent to the AI** fold: the exact input the sentence was written from |
| E-paper screen | The same 800×480 image the ESP32 displays |

## When it speaks

Only the engine's numbers decide. Thresholds are in `config.yaml` under `coach`.

| It speaks when | Setting |
|---|---|
| The coached side's move lost at least 150 centipawns (a mistake) or 300 (a blunder) | `mistake_cp` |
| The coached side had a mate in 3 or less and let it go | |
| The opponent's move threatens to win at least 250 centipawns, or mate, through a fork, pin, skewer, discovered attack or back-rank mate | `threat_cp` |

After a capture it does not warn about threats: the obvious one is "recapture". A threat warning
never names your reply; it says what to watch for.

## The pieces

| Module | Job |
|---|---|
| [`coach/game.py`](../../coach/game.py) | Game state from FEN snapshots: the one legal move that explains the new placement, takebacks, misreads flagged and ignored |
| [`coach/judge.py`](../../coach/judge.py) | Asks the engine (any engine: see [Plug in your engine](Plug-in-your-engine.md)); caches by position; the threat check |
| [`coach/motifs.py`](../../coach/motifs.py) | Names the tactic: fork, pin, skewer, discovered attack, hanging piece, back-rank mate, allowed or missed mate |
| [`coach/coach.py`](../../coach/coach.py) | Speak or stay silent; engine facts into a prompt; the template fallback |
| [`ai/`](../../ai) | The AI that words it (see [Pick your AI](Pick-your-AI.md)) |
| [`coach/memory.py`](../../coach/memory.py) | SQLite: games, mistakes, tactic tags; streaks like "3rd game in a row" |
| [`coach/display.py`](../../coach/display.py) | Pillow → 1-bit 800×480 image for the e-paper |
| [`coach/service.py`](../../coach/service.py) | Ties it together. Analysis runs on one worker thread, so a posted position returns at once |
| [`coach/server.py`](../../coach/server.py) | The HTTP endpoints and the web page ([`coach/static/index.html`](../../coach/static/index.html)) |
| [`coach/replay.py`](../../coach/replay.py) | Replay mode: a PGN's positions on a timer, in-process or over HTTP |
| [`chessreader/coach_bridge.py`](../../chessreader/coach_bridge.py) | The camera side: posts each move, in order, on a background thread |

## HTTP interface

Anything that can post a FEN can drive the coach: the camera here, a DGT board, a script.

| Endpoint | Used by |
|---|---|
| `POST /position {"fen": "..."}` | The camera, after each move it reads. Answers `move`, `takeback`, `same` or `rejected` (with a reason) |
| `POST /game/new {"white", "black", "player", "fen"}` | The camera, at game start (`player`: white, black or both) |
| `POST /game/end {"result": "1-0"}` | The camera, at game end. Checkmate and stalemate end the game on their own |
| `POST /player {"player": "black"}` | The page's side picker: coach that side from the next move on |
| `GET /display.bmp`, `GET /display/version` | The e-paper ESP32 |
| `GET /`, `GET /api/state`, `GET /board.svg`, `GET /display.png` | The web page |
| `GET /api/demos`, `POST /replay {"pgn", "interval", "noise"}` | The page's Replay demo button |

Only the piece placement of the FEN is compared. Cameras often get castling rights or the side to
move wrong, and the coach tracks those itself.

## Memory

`coach.db` (SQLite, git-ignored) holds every game, each mistake with its position and the tactic
tags behind it. The recurring-weakness line counts consecutive games with the same tag. Delete the
file to start fresh. To keep separate memories per player, point `coach.db` at different files.

## Not built yet

The post-game review (turning points, the recurring weakness, three things to drill) has its
plumbing: the review model setting, the page's review card, the `on_game_end` hook in
`coach/service.py`. Nothing writes the review yet. It is a good first feature for a fork.

*Jih et al., 2026*
