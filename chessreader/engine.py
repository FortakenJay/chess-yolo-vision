"""Engine analysis in a background thread so it never blocks the vision loop.

Only the newest position is analysed: if moves arrive faster than the engine finishes,
older positions are skipped. Results go to every registered listener. The engine itself is
whatever config.yaml names (Stockfish, another UCI program, or a Python class): see engines/.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass, field

import chess

from engines import Engine, EngineError, Line, find_stockfish, load_engine

from .settings import EngineSettings

logger = logging.getLogger(__name__)

__all__ = ["Analysis", "EngineWorker", "find_stockfish"]


@dataclass
class Analysis:
    fen: str
    eval_cp: int | None  # centipawns from White's point of view
    mate: int | None  # moves to mate from White's point of view
    best_move: str | None  # SAN
    pv: list[str] = field(default_factory=list)  # SAN
    wdl: tuple[int, int, int] | None = None  # White win/draw/loss per mille
    depth: int | None = None
    lines: list[tuple[str, str]] = field(default_factory=list)  # (eval text, SAN line) for each line

    @property
    def eval_text(self) -> str:
        return _score_text(self.eval_cp, self.mate)


def _score_text(cp: int | None, mate: int | None) -> str:
    if mate is not None:
        return f"M{mate}" if mate > 0 else f"-M{-mate}"
    if cp is None:
        return "?"
    return f"{cp / 100:+.2f}"


def _san_line(board: chess.Board, moves: list[chess.Move]) -> list[str]:
    b = board.copy(stack=False)
    out = []
    for move in moves:
        if not b.is_legal(move):
            break
        out.append(b.san(move))
        b.push(move)
    return out


def to_analysis(board: chess.Board, lines: list[Line]) -> Analysis:
    """What the Board window shows, from the engine's lines (best first)."""
    top = lines[0]
    pv = _san_line(board, top.pv)
    return Analysis(
        fen=board.fen(),
        eval_cp=None if top.mate is not None else top.cp,
        mate=top.mate,
        best_move=pv[0] if pv else None,
        pv=pv,
        wdl=top.wdl,
        depth=top.depth,
        lines=[(_score_text(ln.cp, ln.mate), " ".join(_san_line(board, ln.pv[:6]))) for ln in lines],
    )


class EngineWorker:
    def __init__(self, settings: EngineSettings, factory: Callable[[], Engine] | None = None) -> None:
        self.think_time_s = settings.think_time_s
        self.multipv = settings.multipv
        # built on the worker thread: starting a program or importing a plugin must not stall the windows
        self._factory = factory or (
            lambda: load_engine(settings.kind, settings.path, settings.plugin, dict(settings.options))
        )
        self.listeners: list[Callable[[Analysis], None]] = []
        self.latest: Analysis | None = None
        self.name: str | None = None  # set once the engine has started
        self._pending: chess.Board | None = None
        self._cond = threading.Condition()
        self._stop = False
        self._thread: threading.Thread | None = None

    def start(self) -> EngineWorker:
        self._thread = threading.Thread(target=self._run, name="Engine", daemon=True)
        self._thread.start()
        return self

    def submit(self, board: chess.Board) -> None:
        with self._cond:
            self._pending = board.copy()
            self._cond.notify()

    def stop(self) -> None:
        with self._cond:
            self._stop = True
            self._cond.notify()
        if self._thread is not None:
            self._thread.join(timeout=5)

    def _run(self) -> None:
        try:
            engine = self._factory()
        except EngineError as exc:
            logger.warning("%s; analysis off", exc)
            return
        self.name = engine.name
        try:
            while True:
                with self._cond:
                    while self._pending is None and not self._stop:
                        self._cond.wait()
                    if self._stop or self._pending is None:
                        return
                    board, self._pending = self._pending, None
                if board.is_game_over():
                    continue
                try:
                    lines = engine.analyse(board, self.think_time_s, self.multipv)
                except Exception as exc:  # a plugin under development may raise anything
                    logger.warning("%s failed on %s: %s", engine.name, board.fen(), exc)
                    continue
                if not lines:
                    logger.warning("%s returned no lines for %s", engine.name, board.fen())
                    continue
                result = to_analysis(board, lines)
                self.latest = result
                for listener in self.listeners:
                    try:
                        listener(result)
                    except Exception:
                        logger.exception("Analysis listener failed")
        finally:
            engine.close()
