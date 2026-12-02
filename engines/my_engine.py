"""YOUR ENGINE GOES HERE. This file is the one you edit.

Turn it on in config.yaml:

    engine:
      kind: python
      plugin: engines.my_engine:MyEngine

Then check it against the contract before you play a game with it:

    python run.py engine check

Pick the route that matches what you have.

ROUTE A  You have an evaluation function ("who is winning in this position?").
         Keep the class below as it is and rewrite `evaluate`. The search comes from
         ExampleEngine, so you get a working engine after editing one function.

ROUTE B  You have your own search.
         Change the base class to `Engine` and write `analyse` yourself. The commented block at
         the bottom is the smallest version that passes the contract.

ROUTE C  Your engine is a program (C++, Rust, Java, ...) that speaks UCI.
         You don't need this file. Set `engine.kind: uci` and `engine.path` in config.yaml.

The manual with pictures: docs/humans/Plug in your engine.md
"""

from __future__ import annotations

import chess

from .example_engine import PIECE_VALUE, ExampleEngine


class MyEngine(ExampleEngine):
    name = "MyEngine 0.1"  # shown in the Board window, the coach page and the logs
    max_depth = 5  # plies to look ahead at most; the clock usually stops the search sooner

    def evaluate(self, board: chess.Board) -> int:
        """Who is winning, in centipawns (100 = one pawn), FOR THE SIDE TO MOVE.

        Positive means the player whose turn it is stands better. This starter only counts
        material. Replace it with your own ideas: king safety, pawn structure, mobility, ...
        """
        score = 0
        for piece in board.piece_map().values():
            value = PIECE_VALUE[piece.piece_type]
            score += value if piece.color == board.turn else -value
        return score


# ROUTE B, the smallest engine that meets the contract. It plays the first legal move and calls
# every position equal, so it is useless at chess and perfect as a skeleton:
#
# from .base import Engine, Line
#
# class MyEngine(Engine):
#     name = "MyEngine 0.1"
#
#     def analyse(self, board: chess.Board, time_s: float, lines: int = 1) -> list[Line]:
#         move = next(iter(board.legal_moves))          # your search picks this
#         score_for_mover = 0                           # your evaluation, in centipawns
#         return [Line.for_side_to_move(board, [move], cp=score_for_mover)]
