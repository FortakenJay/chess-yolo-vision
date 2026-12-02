---
name: verify-change
description: The checks that must pass before a change to this repo is called done: tests, lint, types, the engine contract, and for anything touching the camera code a replay of recorded sessions with zero wrong accepts. Use before committing, when asked "does it still work", and after any refactor.
---

# Verify a change

Run from the project root with the venv active (`source .venv/bin/activate`).

## Always

```bash
python -m pytest -q
ruff check . && ruff format --check .
mypy
python run.py engine check
```

All four pass on `main`. Two tests need a `coach/` folder and skip here; that is expected.

## If you touched `chessreader/` (the camera half)

Unit tests use synthetic scenes. Recorded games are the real test, and the bar is **0 wrong frames,
0 wrong accepts**.

```bash
python tools/eval_sessions.py              # every recorded game with a truth timeline; exits 1 on any wrong frame
python run.py replay sessions/<folder> --pgn tests/data/test_game.pgn
```

For a change that must not alter behaviour, replay every session on the old and the new code and
diff the output: it must be byte-identical. `sessions/` is git-ignored, so this runs only where
games were recorded. If there are no sessions on this machine, say that plainly instead of
claiming the replay passed.

## If you touched `engines/` or `ai/`

```bash
python run.py engine analyse
```

Expect `9... Qc8` flagged in the bundled game, with Stockfish and with the example engine
(`engine.plugin: engines.example_engine:ExampleEngine`). `ai/` has no live check without a key:
`python -m pytest tests/test_ai.py -q` uses canned responses.

These folders, and `chessreader/`, are shared with Pawnder file for file. This repo is the source:
never import `coach` here, and tell the user the same change needs copying to Pawnder.

## If you touched the Board or Camera window

Look at it: `python tools/make_figures.py sessions/<folder>` redraws both from a recorded game.
Then use the `figures-and-windows` skill.

## Rules

- Start servers in a terminal tab or the preview pane. A server started with `&` from a shell
  command keeps the shell busy.
- Never weaken a test to make it pass. A fix for something seen live comes with a test that fails
  on the code before it.
- Docs change in the same commit as the behaviour: `docs/humans/` for people, `docs/llm/` for agents.
- After adding or moving files, refresh the graph: `graphify update .`
