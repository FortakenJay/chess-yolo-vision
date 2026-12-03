# Fork guide

You forked this for your club and you want your own engine in it. Here is the short path, the map
of what to touch, and what you can delete.

## Your first hour

1. **Fork** the repo on GitHub and clone your fork.
2. Do [Setup](Setup.md) part 1. Five minutes, no hardware. You end with Stockfish judging a game
   in your terminal.
3. Switch the judge to the example engine and run the same game again:

   ```yaml
   # config.yaml
   engine:
     kind: python
     plugin: engines.example_engine:ExampleEngine
   ```

   ```bash
   python run.py engine analyse
   ```

   The first line now says `Woodpusher (example engine) judges`. Nothing else changed. That is the
   whole idea of the socket.
4. Open [`engines/my_engine.py`](../../engines/my_engine.py), set `plugin: engines.my_engine:MyEngine`
   and make it yours. The manual is [Plug in your engine](Plug-in-your-engine.md).
5. Before every push:

   ```bash
   python run.py engine check
   ```

   ```bash
   python -m pytest -q
   ```

GitHub runs the same checks on every push (the **Engine contract** job in CI).

## The map

Two folders do the work. You will live in one of them.

| Folder | Job | Touch it when |
|---|---|---|
| [`engines/`](../../engines) | **The judge.** The contract, Stockfish's adapter, the example, your engine | You are building an engine. **Start here** |
| [`chessreader/`](../../chessreader) | The camera: finds the board, reads the moves, draws the windows | You are fixing a misread. Read [How it works](How-it-works.md) first, and replay a session before and after |

And around them:

| Path | What it is |
|---|---|
| `run.py` | The one entry point: `python run.py <command>` |
| `config.yaml` | Every setting, commented. `engine` is at the top |
| `firmware/CameraWebServer/` | The camera's Arduino sketch |
| `ai/` | Optional and off: an AI tie-break for unsure moves. Ignore it until you want it |
| `tests/` | 105 tests. `tests/test_engines.py` is the one about your engine |
| `docs/` | This wiki. `docs/humans/` for people, `docs/llm/` for coding agents |
| `graphify-out/` | A graph of the codebase: `GRAPH_REPORT.md` lists the hubs, `graph.html` is clickable |
| `.claude/skills/` | Skills for coding agents working in this repo |
| `.github/workflows/` | CI, releases, wiki sync |

## What depends on the engine

Knowing this tells you what your engine can break.

| Feature | Needs from the engine |
|---|---|
| Reading moves from the camera | Nothing. The camera never asks the engine which move was played |
| The PGN | Nothing |
| Eval bar and number | `cp` or `mate` of the first line |
| "best: Nf3" and the two lines | `pv` of each line |
| Win/draw/loss percentages | `wdl` (optional; hidden when missing) |
| `engine analyse` | `cp`/`mate` and `pv[0]` |

A broken engine can make the numbers wrong. It cannot corrupt a game record.

## Things to make your own

| Change | Where |
|---|---|
| The engine's name on screen | `name = "..."` in your engine class |
| How long it thinks | `engine.think_time_s` in `config.yaml` |
| Hide the best move during play | `engine.show_best_moves: false` |
| Player names in the PGN | `storage.white` / `storage.black` |
| The opening book | `chessreader/data/openings.tsv`, or `openings.book` for your own file |
| The bundled demo game | `engines/data/demo_fork.pgn`, or pass any PGN to `engine analyse` |

## What you can delete

Each of these stands alone. Remove one and the rest still runs.

| You don't want | Remove | Then |
|---|---|---|
| The AI tie-break | nothing | It is off unless you set `ai.check_unsure_moves: true` |
| YOLO and PyTorch | `ultralytics` from `requirements.txt` | Promotions become queens (fix a knight with **Z** then **T**). Install drops from gigabytes to megabytes |
| The example engine | keep it | `engines/my_engine.py` borrows its search on route A |
| The build diary | `docs/humans/Series-log.md` | It is the story of how the reader was debugged, episode by episode |
| Session recordings | nothing | `storage.record_frames: false` stops saving every frame |

## Ideas that fit a club

- **Engine night.** Every member writes an `evaluate`. Same game, whose engine spots the fork?
- **A rating ladder for engines.** `engines/check.py` shows how to drive any engine; a round-robin
  script is a short step from there.
- **Record club night.** One camera per board, one PGN per game, names from `storage.white` /
  `storage.black`.
- **Add a coach.** [Pawnder](https://github.com/FortakenJay/pawnder) is this code plus a coach that
  speaks when a player blunders. Your engine plugs into it unchanged.

## Keeping up with the original

```bash
git remote add upstream https://github.com/FortakenJay/chess-yolo-vision.git
```

```bash
git fetch upstream
```

```bash
git merge upstream/main
```

Your engine lives in `engines/my_engine.py` and your settings in `config.yaml`. Keep your changes
there and merges stay quiet.

## License

MIT. Use it, change it, ship it. Keep the license file.

*Jih et al., 2026*
