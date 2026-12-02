# Agent instructions

This is **Chess YOLO Vision**: an ESP32 camera reads a real chess board (`chessreader/`) and a
swappable engine judges the positions (`engines/`). It stops at the record: a PGN and an evaluation.

`chessreader/`, `engines/` and `ai/` are shared, file for file, with `FortakenJay/pawnder`, which
adds a coach. This repo is the source for them. Never import `coach` from here.

Before changing code, read:

1. `docs/llm/INDEX.md`
2. `docs/llm/SYSTEM.md` (the invariants)
3. The `docs/llm/_*.md` file for the folder you are touching

Find things with `docs/llm/FILEMAP.md` and the code graph in `graphify-out/` (`GRAPH_REPORT.md`;
`graphify query "..."`). After adding or moving files: `graphify update .`

Skills for the common jobs are in `.claude/skills/`: `plug-in-engine`, `verify-change`,
`figures-and-windows`, `jih-et-al-voice`, `navigate-codebase`. UI/UX review skills are
restored with `npx skills install` (from `skills-lock.json`).

## Before you call a change done

```
python -m pytest -q
ruff check . && ruff format --check .
mypy
python run.py engine check
```

Touched `chessreader/`? Also replay the recorded sessions: 0 wrong accepts
(`python tools/eval_sessions.py`). If no sessions exist on this machine, say so.

## Do not

- Let the engine decide which move was played.
- Read, print or commit `.env` or `firmware/**/wifi_config.h`.
- Start a server with `&` from a shell command; use a terminal tab.
- Rewrite `docs/humans/` unless behaviour changed. When it did, update it in the same change, in
  the voice described by the `jih-et-al-voice` skill.
