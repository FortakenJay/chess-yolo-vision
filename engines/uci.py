"""Any UCI program as an engine: Stockfish, or one you compiled yourself.

UCI is the text protocol chess programs speak over stdin/stdout. If your engine is written in C++,
Rust, Java or anything else and answers `uci`, `position` and `go`, it works here with no Python
at all: set `engine.kind: uci` and `engine.path` in config.yaml.
"""

from __future__ import annotations

import logging
import shutil
from pathlib import Path

import chess
import chess.engine

from .base import Engine, EngineError, Line

logger = logging.getLogger(__name__)

# where Stockfish usually ends up: Homebrew (Apple silicon, Intel), Linux packages
_COMMON_PATHS = (
    "/opt/homebrew/bin/stockfish",
    "/usr/local/bin/stockfish",
    "/usr/games/stockfish",
    "/usr/bin/stockfish",
)
_LOCAL_DIRS = (Path(__file__).resolve().parent / "bin", Path(__file__).resolve().parent)


def find_stockfish(configured: str | Path | None = None) -> str | None:
    """The configured Stockfish if it exists, else one on PATH, in a usual place or in engines/bin/.

    config.yaml may hold a path from another computer (a Windows .exe on a Mac); falling back
    keeps analysis working without editing it.
    """
    if configured and Path(configured).exists():
        return str(configured)
    candidates: list[str | None] = [shutil.which("stockfish"), *_COMMON_PATHS]
    for folder in _LOCAL_DIRS:
        candidates += sorted(str(p) for p in folder.glob("stockfish*") if p.is_file())
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            if configured:
                logger.info("Stockfish not at %s; using %s", configured, candidate)
            return candidate
    return None


class UciEngine(Engine):
    def __init__(self, path: str | Path | list[str], options: dict | None = None, threads: int = 2) -> None:
        """`path` is the program, or a command list such as ["python", "my_uci_engine.py"]."""
        command = [str(part) for part in path] if isinstance(path, list) else [str(path)]
        self.path = command[-1]
        if not Path(self.path).exists():
            raise EngineError(f"No engine program at {self.path}. Check engine.path in config.yaml")
        try:
            self._engine = chess.engine.SimpleEngine.popen_uci(command)
        except Exception as exc:
            raise EngineError(
                f"Couldn't start {self.path} as a UCI engine ({exc}). "
                "Run it in a terminal and type `uci`: it must answer `uciok`"
            ) from exc
        self.name = self._engine.id.get("name", Path(self.path).name)
        # only set what this engine says it has: a home-made engine may have no Threads or WDL option
        wanted = {"Threads": threads, "UCI_ShowWDL": True, **(options or {})}
        supported = {k: v for k, v in wanted.items() if k in self._engine.options}
        for missing in sorted(set(options or {}) - set(supported)):
            logger.warning("%s has no UCI option %r; ignoring it", self.name, missing)
        try:
            self._engine.configure(supported)
        except chess.engine.EngineError as exc:
            logger.warning("%s rejected its options (%s); using its defaults", self.name, exc)
        self._multipv = "MultiPV" in self._engine.options

    def analyse(self, board: chess.Board, time_s: float, lines: int = 1) -> list[Line]:
        infos = self._engine.analyse(
            board, chess.engine.Limit(time=time_s), multipv=max(1, lines) if self._multipv else 1
        )
        out = []
        for info in infos:
            score = info.get("score")
            if score is None:
                continue
            white = score.white()
            wdl = info.get("wdl")
            w = wdl.white() if wdl is not None else None
            out.append(
                Line(
                    pv=list(info.get("pv", [])),
                    cp=None if white.is_mate() else white.score(),
                    mate=white.mate(),
                    wdl=(w.wins, w.draws, w.losses) if w is not None else None,
                    depth=info.get("depth"),
                )
            )
        return out

    def close(self) -> None:
        try:
            self._engine.quit()
        except Exception:  # already gone
            self._engine.close()
