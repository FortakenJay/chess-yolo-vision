# Fork guide

You forked this for your club and you want your own engine in it. Here is the short path, the map
of what to touch, and what you can delete.

## Your first hour

1. **Fork** the repo on GitHub and clone your fork.
2. Do [Setup](Setup.md) part 1. Five minutes, no hardware. You end with the coach judging a demo
   game in your browser.
3. Switch the judge to the example engine and watch the same game again:

   ```yaml
   # config.yaml
   engine:
     kind: python
     plugin: engines.example_engine:ExampleEngine
   ```

   ```bash
   python run.py coach --replay coach/data/demo2_sicilian.pgn --player black
   ```

   The page header now says `Woodpusher (example engine) judges`. Nothing else changed. That is
   the whole idea of the socket.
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

Four folders do the work. You will live in one of them.

| Folder | Job | Touch it when |
|---|---|---|
| [`engines/`](../../engines) | **The judge.** The contract, Stockfish's adapter, the example, your engine | You are building an engine. **Start here** |
| [`ai/`](../../ai) | The words. One client, a table of providers | You want another AI provider |
| [`coach/`](../../coach) | When to speak, tactics, memory, web page, e-paper image | You want the coach to say other things |
| [`chessreader/`](../../chessreader) | The camera: finds the board, reads the moves | You are fixing a misread. Read [How it works](How-it-works.md) first, and replay a session before and after |

And around them:

| Path | What it is |
|---|---|
| `run.py` | The one entry point: `python run.py <command>` |
| `config.yaml` | Every setting, commented. `engine`, `ai` and `coach` are at the top |
| `.env.example` | Copy to `.env` for your AI key |
| `firmware/` | The two Arduino sketches: camera and e-paper |
| `tests/` | 115 tests. `tests/test_engines.py` is the one about your engine |
| `docs/` | This wiki. `docs/humans/` for people, `docs/llm/` for coding agents |
| `graphify-out/` | A graph of the codebase: `GRAPH_REPORT.md` lists the hubs, `graph.html` is clickable |
| `.claude/skills/`, `.agents/skills/` | Skills for coding agents: project tasks and UI/UX review |
| `.github/workflows/` | CI, releases, wiki sync |

## What depends on the engine

Knowing this tells you what your engine can break.

| Feature | Needs from the engine |
|---|---|
| Reading moves from the camera | Nothing. The camera never asks the engine which move was played |
| Eval bar and number | `cp` or `mate` of the first line |
| "best: Nf3" and the two lines | `pv` of each line |
| Win/draw/loss percentages | `wdl` (optional; hidden when missing) |
| Coach: mistake or not | `cp`/`mate` before and after the move |
| Coach: "allows Nxd5" and the tactic's name | A `pv` of two or more moves |
| Coach: threat warnings | Sensible scores on a position where the side to move was flipped |

## Things to make your own

| Change | Where |
|---|---|
| The engine's name on screen | `name = "..."` in your engine class |
| The coach's name | `title` in `coach/display.py` (e-paper) and the `<h1>` in `coach/static/index.html` |
| How strict the coach is | `coach.mistake_cp` and `coach.threat_cp` in `config.yaml` |
| The coach's tone | `LIVE_SYSTEM` in `coach/coach.py`: the instruction the AI gets |
| The template sentences | `_mistake_template` in `coach/coach.py` |
| Colours of the web page | The `:root` block at the top of `coach/static/index.html` |
| Player names in the PGN | `storage.white` / `storage.black` |
| The opening book | `chessreader/data/openings.tsv`, or `openings.book` for your own file |

## What you can delete

Each of these stands alone. Remove one and the rest still runs.

| You don't want | Remove | Then |
|---|---|---|
| The AI | nothing | Set `ai.provider: off` |
| The coach | nothing | Set `coach.url: ''`. The camera, Board window and PGN work alone |
| The e-paper screen | `firmware/EinkCoach/` | The coach still serves the web page |
| The camera | nothing | Use `coach --replay`, or post FENs from your own source |
| YOLO and PyTorch | `ultralytics` from `requirements.txt` | Promotions become queens (fix a knight with **Z** then **T**). Install drops from gigabytes to megabytes |
| The example engine | keep it | `engines/my_engine.py` borrows its search on route A |
| The build diary | `docs/humans/Series-log.md` | It is the story of how the reader was debugged, episode by episode |

## Ideas that fit a club

- **Engine night.** Every member writes an `evaluate`. Same demo games, whose engine spots the fork?
- **A rating ladder for engines.** `engines/check.py` shows how to drive any engine; a round-robin
  script is a short step from there.
- **The post-game review.** The plumbing exists and nothing writes it yet ([The coach](The-coach.md#not-built-yet)).
- **A second board.** The coach takes FENs over HTTP, so two cameras can feed two coaches on two ports.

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
