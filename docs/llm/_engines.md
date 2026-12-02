# _engines

Globs: `engines/**` `chessreader/engine.py` `chessreader/doctor.py` `tests/test_engine.py` `tests/test_engines.py`

## Contract

```python
class Engine(ABC):
    name: str

    def analyse(self, board: chess.Board, time_s: float, lines: int = 1) -> list[Line]: ...
    def close(self) -> None: ...


@dataclass
class Line:
    pv: list[chess.Move]  # pv[0] is the move to play
    cp: int | None  # centipawns, WHITE's point of view; None when mate is set
    mate: int | None  # + White mates in n, - Black mates in n
    wdl: tuple[int, int, int] | None
    depth: int | None
```

Callers guarantee: never a finished game, one thread at a time. Engines guarantee: ≥1 line, legal
`pv[0]`, board left unchanged, back in about `time_s`.

## Selection

`config.yaml` `engine.kind`: `stockfish` (find it; `path` optional) | `uci` (`path` required) |
`python` (`plugin: module:Class`). `engines.loader.load_engine` raises `EngineError` with a message
that names the setting to fix. Keep those messages actionable; tests match on them.

## Consumers

- `chessreader/engine.py` `EngineWorker(settings.engine, factory=None)`: builds the engine on its own
  thread, analyses only the newest position, converts with `to_analysis` to `Analysis` (SAN strings,
  eval text) for `play.render_board`. On `EngineError`: log, analysis off.
- `chessreader/doctor.py` `cmd_engine` (the 13 checks), `cmd_engine_analyse` → `judge_game(engine, game,
  time_s)`: one row per move, drop = mover's score before minus after, `?` at 150, `??` at 300.
- In Pawnder, `coach/judge.py` is a third consumer. Do not import it here.

## Gotchas

- `UciEngine` accepts a path or a command list (`[sys.executable, "script.py"]`); tests use the list.
- python-chess raises on unknown UCI options: filter by `engine.options` first.
- `multipv` is forced to 1 when the engine has no `MultiPV`.
- `ExampleEngine` time check is every 512 nodes; depth 1 always completes so there is always a line.
- `my_engine.py` must keep passing `check_engine` as shipped: CI runs it.
- `find_stockfish` looks in `engines/bin/` and `engines/` for `stockfish*`; both are git-ignored patterns.

## Tests

`tests/test_engines.py` (contract on both shipped engines, loader errors, wrong-side detection,
option-less UCI engine, worker, `engine check` and `engine analyse`). Two tests need a `coach/` folder
and `importorskip` here. Add new engines to the parametrized contract test.
