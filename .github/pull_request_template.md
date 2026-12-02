## What changed

<!-- One or two sentences. What does it do now that it didn't before? -->

## How I checked it

- [ ] `python -m pytest -q` passes
- [ ] `ruff check . && ruff format --check . && mypy` pass
- [ ] Engine changed? `python run.py engine check` passes
- [ ] Vision changed? Replayed a recorded session: 0 wrong accepts (`python run.py replay sessions/<folder> --pgn <game.pgn>`)
- [ ] Docs updated in the same change (`docs/humans/` for people, `docs/llm/` for agents)
