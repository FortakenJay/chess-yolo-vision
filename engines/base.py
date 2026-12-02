"""The contract every engine meets. This file is the whole interface.

An engine gets a position and a time budget. It answers with its best lines. That is all the
camera and the coach ever ask of it, so Stockfish and an engine you wrote yourself plug into the
same socket.

    board  ──▶  Engine.analyse(board, time_s, lines)  ──▶  [Line, Line, ...]   best first
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import chess


@dataclass
class Line:
    """One line the engine considered: the moves, and who is winning after them.

    Scores are always from WHITE's point of view, whoever is to move. Positive = good for White.
    Most home-made searches score for the side to move instead; `Line.for_side_to_move` converts.
    """

    pv: list[chess.Move] = field(default_factory=list)  # the line; pv[0] is the move to play
    cp: int | None = None  # centipawns for White (100 = one pawn); None when `mate` is set
    mate: int | None = None  # moves to mate: +3 = White mates in 3, -2 = Black mates in 2
    wdl: tuple[int, int, int] | None = None  # optional: White win/draw/loss, per mille
    depth: int | None = None  # optional: how deep the search went

    @classmethod
    def for_side_to_move(
        cls,
        board: chess.Board,
        pv: list[chess.Move],
        cp: int | None = None,
        mate: int | None = None,
        depth: int | None = None,
    ) -> Line:
        """Build a Line from a score seen by the side to move (the usual negamax convention)."""
        sign = 1 if board.turn == chess.WHITE else -1
        return cls(
            pv=list(pv),
            cp=None if cp is None or mate is not None else sign * cp,
            mate=None if mate is None else sign * mate,
            depth=depth,
        )


class Engine(ABC):
    """Subclass this, fill in `analyse`, and point config.yaml at your class."""

    name: str = "unnamed engine"

    @abstractmethod
    def analyse(self, board: chess.Board, time_s: float, lines: int = 1) -> list[Line]:
        """Think about `board` for about `time_s` seconds and return up to `lines` lines, best first.

        Rules of the socket:
        - Return at least one Line, and its pv must start with a legal move.
        - Leave `board` exactly as you found it (push and pop, or work on `board.copy()`).
        - Never called on a finished game, so there is always a legal move.
        - Called from one thread at a time.
        """

    def close(self) -> None:  # noqa: B027 (optional hook, not abstract: most Python engines hold nothing open)
        """Release anything you opened (a subprocess, a file). Called once at shutdown."""


class EngineError(RuntimeError):
    """The engine could not be found, started or loaded. The message says what to fix."""
