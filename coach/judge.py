"""The judge: asks the engine and remembers its answers. Every verdict the coach gives starts here.

The engine is whatever config.yaml names (Stockfish, another UCI program, your own Python class).
Evaluations are cached by FEN, so the position after one move is the position before the next and
is only analysed once.
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, field

import chess

from chessreader.settings import EngineSettings
from engines import Engine, EngineError, load_engine

logger = logging.getLogger(__name__)

MATE_CP = 10_000  # a mate in n scores MATE_CP - n
CLAMP_CP = 800  # beyond this the game is decided; losing more doesn't make a mistake bigger


@dataclass
class Eval:
    white_cp: int  # centipawns for White; mates are ±(MATE_CP - n)
    mate: int | None  # moves to mate, + = White mates; 0 = the side to move is checkmated
    best: chess.Move | None
    pv: list[chess.Move] = field(default_factory=list)

    def cp(self, color: chess.Color) -> int:
        return self.white_cp if color == chess.WHITE else -self.white_cp

    def clamped(self, color: chess.Color) -> int:
        return max(-CLAMP_CP, min(CLAMP_CP, self.cp(color)))

    def mate_for(self, color: chess.Color) -> int | None:
        """Moves until `color` mates, or None."""
        if self.mate is None or self.mate == 0:
            return None
        n = self.mate if color == chess.WHITE else -self.mate
        return n if n > 0 else None

    @property
    def text(self) -> str:
        if self.mate is not None:
            return "#" if self.mate == 0 else (f"M{self.mate}" if self.mate > 0 else f"-M{-self.mate}")
        return f"{self.white_cp / 100:+.1f}"


def san_line(board: chess.Board, moves: list[chess.Move], limit: int = 6) -> list[str]:
    b = board.copy(stack=False)
    out = []
    for move in moves[:limit]:
        if not b.is_legal(move):
            break
        out.append(b.san(move))
        b.push(move)
    return out


class Judge:
    def __init__(self, engine: Engine, time_s: float = 0.4) -> None:
        self.engine = engine
        self.time_s = time_s
        self._lock = threading.Lock()
        self._cache: dict[str, Eval] = {}

    @classmethod
    def from_settings(cls, settings: EngineSettings | None = None, time_s: float = 0.4) -> Judge:
        """Start the configured engine. Raises engines.EngineError if it can't be found or loaded."""
        s = settings or EngineSettings()
        return cls(load_engine(s.kind, s.path, s.plugin, dict(s.options)), time_s)

    @property
    def name(self) -> str:
        return self.engine.name

    def analyse(self, board: chess.Board) -> Eval:
        key = board.fen()
        if key in self._cache:
            return self._cache[key]
        if board.is_checkmate():
            ev = Eval(-MATE_CP if board.turn == chess.WHITE else MATE_CP, 0, None)
        elif board.is_game_over():
            ev = Eval(0, None, None)
        else:
            with self._lock:
                lines = self.engine.analyse(board, self.time_s, 1)
            if not lines:
                raise EngineError(f"{self.engine.name} returned no line for {key}")
            top = lines[0]
            white_cp = top.cp or 0
            if top.mate is not None:  # a mate in n counts as MATE_CP - n for the side that mates
                white_cp = (MATE_CP - abs(top.mate)) * (1 if top.mate > 0 else -1)
            ev = Eval(white_cp, top.mate, top.pv[0] if top.pv else None, list(top.pv))
        if len(self._cache) > 5000:
            self._cache.clear()
        self._cache[key] = ev
        return ev

    def threat(self, board: chess.Board) -> tuple[Eval, int] | None:
        """What the opponent would do if the side to move passed: (their eval, how much they'd gain).

        None when passing isn't meaningful (in check, or the game is over).
        """
        if board.is_check() or board.is_game_over():
            return None
        now = self.analyse(board)
        passed = board.copy(stack=False)  # no move history: engines have no portable null move
        passed.turn, passed.ep_square = not board.turn, None
        ev = self.analyse(passed)
        opponent = not board.turn
        return ev, ev.clamped(opponent) - now.clamped(opponent)

    def close(self) -> None:
        with self._lock:
            self.engine.close()
