"""Woodpusher: a complete man-made engine in one file, to read before you write your own.

It is weak on purpose (it sees about four moves ahead) and it is all here: an evaluation function,
a search, and the glue that turns the search result into the `Line`s the app wants. Try it:

    engine:
      kind: python
      plugin: engines.example_engine:ExampleEngine

How it thinks
    evaluate()   counts material and where the pieces stand. One number: good or bad for the mover.
    _negamax()   tries every move, then every reply, a few moves deep, and keeps the best line.
                 Alpha-beta skips lines that are already worse than one it has.
    _quiesce()   at the end of a line, keeps capturing until the position is quiet, so it does not
                 stop counting in the middle of a trade.
    analyse()    searches one move deeper each round until the time runs out.
"""

from __future__ import annotations

import time

import chess

from .base import Engine, Line

MATE = 100_000  # a checkmate n plies away scores MATE - n, so nearer mates win
INF = 10 * MATE

PIECE_VALUE = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330, chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0}

# Where a piece likes to stand, from White's side with a1 first (index = square). Black mirrors it.
# Small numbers on purpose: they break ties between moves that keep the same material.
_CENTER = [min(f, 7 - f) + min(r, 7 - r) for r in range(8) for f in range(8)]  # 0 at the rim, 6 in the middle
PIECE_SQUARE = {
    chess.PAWN: [0] * 8
    + [5 * (r - 1) + (8 if f in (3, 4) and r > 1 else 0) for r in range(1, 7) for f in range(8)]
    + [0] * 8,
    chess.KNIGHT: [6 * c - 20 for c in _CENTER],
    chess.BISHOP: [3 * c - 8 for c in _CENTER],
    chess.ROOK: [10 if r == 6 else 0 for r in range(8) for _ in range(8)],  # rooks like the 7th rank
    chess.QUEEN: [c - 3 for c in _CENTER],
    chess.KING: [-8 * c + 12 for c in _CENTER],  # stay in the corner (no endgame knowledge: yours can do better)
}


class _OutOfTimeError(Exception):
    pass


class ExampleEngine(Engine):
    name = "Woodpusher (example engine)"
    max_depth = 5  # plies; the clock usually stops it sooner

    def __init__(self) -> None:
        self._deadline = 0.0
        self._nodes = 0

    # ------------------------------------------------------------------ evaluation

    def evaluate(self, board: chess.Board) -> int:
        """Centipawns from the point of view of the side to move. Override this to change its taste."""
        score = 0
        for square, piece in board.piece_map().items():
            table = PIECE_SQUARE[piece.piece_type]
            where = square if piece.color == chess.WHITE else chess.square_mirror(square)
            value = PIECE_VALUE[piece.piece_type] + table[where]
            score += value if piece.color == chess.WHITE else -value
        return score if board.turn == chess.WHITE else -score

    # ------------------------------------------------------------------ search

    def _tick(self) -> None:
        self._nodes += 1
        if self._nodes % 512 == 0 and time.monotonic() > self._deadline:
            raise _OutOfTimeError

    def _ordered(self, board: chess.Board, captures_only: bool = False) -> list[chess.Move]:
        """Captures of big pieces by small ones first: alpha-beta cuts more when good moves come early."""

        def key(move: chess.Move) -> int:
            victim = board.piece_type_at(move.to_square)
            attacker = board.piece_type_at(move.from_square) or chess.PAWN
            gain = PIECE_VALUE[victim] * 10 - PIECE_VALUE[attacker] if victim else 0
            return gain + (9000 if move.promotion else 0)

        moves = board.generate_legal_captures() if captures_only else board.legal_moves
        return sorted(moves, key=key, reverse=True)

    def _quiesce(self, board: chess.Board, alpha: int, beta: int, depth: int = 4) -> int:
        self._tick()
        stand = self.evaluate(board)  # the mover may always decline to capture
        if stand >= beta or depth == 0:
            return stand
        alpha = max(alpha, stand)
        for move in self._ordered(board, captures_only=True):
            board.push(move)
            score = -self._quiesce(board, -beta, -alpha, depth - 1)
            board.pop()
            if score >= beta:
                return score
            alpha = max(alpha, score)
        return alpha

    def _negamax(self, board: chess.Board, depth: int, alpha: int, beta: int, ply: int) -> tuple[int, list[chess.Move]]:
        """Best score for the side to move and the line that gets it."""
        self._tick()
        moves = self._ordered(board)
        if not moves:  # no legal move: checkmate if in check, else stalemate
            return (-(MATE - ply) if board.is_check() else 0), []
        if board.is_insufficient_material() or board.is_repetition(2) or board.is_fifty_moves():
            return 0, []
        if depth == 0:
            return self._quiesce(board, alpha, beta), []
        best_line: list[chess.Move] = []
        for move in moves:
            board.push(move)
            score, line = self._negamax(board, depth - 1, -beta, -alpha, ply + 1)
            score = -score
            board.pop()
            if score > alpha:
                alpha, best_line = score, [move, *line]
                if alpha >= beta:
                    break  # the opponent already has a better option elsewhere: stop looking here
        return alpha, best_line

    def _search_root(self, board: chess.Board, depth: int, lines: int) -> list[tuple[int, list[chess.Move]]]:
        """Every legal move scored at `depth`, best first. With lines=1 the window narrows as it goes."""
        scored = []
        alpha = -INF
        for move in self._ordered(board):
            board.push(move)
            score, line = self._negamax(board, depth - 1, -INF, -alpha if lines == 1 else INF, 1)
            board.pop()
            score = -score
            scored.append((score, [move, *line]))
            alpha = max(alpha, score)
        scored.sort(key=lambda item: item[0], reverse=True)
        return scored

    # ------------------------------------------------------------------ the socket

    def analyse(self, board: chess.Board, time_s: float, lines: int = 1) -> list[Line]:
        work = board.copy()  # never touch the caller's board (running out of time leaves `work` mid-line)
        self._nodes = 0
        self._deadline = float("inf")  # depth 1 always finishes: there must be an answer
        best = self._search_root(work, 1, lines)
        reached = 1
        self._deadline = time.monotonic() + time_s
        for depth in range(2, self.max_depth + 1):
            try:
                best = self._search_root(work, depth, lines)
                reached = depth
            except _OutOfTimeError:
                break
            if abs(best[0][0]) > MATE - 100:
                break  # a forced mate: deeper won't change it
        out = []
        for score, pv in best[:lines]:
            if abs(score) > MATE - 1000:  # a mate score: turn plies into moves
                moves = (MATE - abs(score) + 1) // 2
                out.append(Line.for_side_to_move(board, pv, mate=moves if score > 0 else -moves, depth=reached))
            else:
                out.append(Line.for_side_to_move(board, pv, cp=score, depth=reached))
        return out
