# DECISIONS

Settled. Each line: the choice, then the reason. Full versions: `docs/humans/Decision-log.md`.

| Choice | Reason |
|---|---|
| Moves are read from image change + legality, not piece detection | YOLO found 9 to 15 of 32 pieces on this camera |
| The engine never picks the played move | Otherwise blunders get "corrected" in the record |
| Unsure → ask; never guess | Target is 0 wrong accepts |
| Engine behind one contract (`engines/base.py`) | Forkers plug in their own engine; UCI or Python |
| Socket scores are White's point of view | One place for the sign bug; the checker tests it |
| Only announced UCI options are set | Young engines lack Threads / MultiPV / WDL |
| Tier 3 uses one OpenAI-compatible AI client with a provider table | Any key works; no vendor SDK for an off-by-default feature |
| Settings in `config.yaml`, secrets in `.env` | One place to configure |
| This repo stops at the record; a coach is a listener over HTTP (`coach.url`) | Someone plugging in an engine gets the reader without a coach |
| Pawnder = these files + `coach/`; `chessreader` only checks whether `coach` exists | The shared folders stay identical in both repos |
| Third-party skills locked in `skills-lock.json`, not committed | Size and licensing |
| Graph is code-only (`.graphifyignore`) | Rebuild is free and deterministic |
| YOLO is an optional extra (`.[yolo]`) | PyTorch is gigabytes; only promotions need it |
