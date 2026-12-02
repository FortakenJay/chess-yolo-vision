"""The smallest UCI engine: no options at all, plays the first legal move. Used by tests/test_engines.py.

A home-made engine often starts like this, with no Threads, MultiPV or WDL option. The app must
still run it.
"""

import sys

import chess

board = chess.Board()
for raw in sys.stdin:
    words = raw.split()
    if not words:
        continue
    if words[0] == "uci":
        print("id name Tiny UCI\nid author tests\nuciok", flush=True)
    elif words[0] == "isready":
        print("readyok", flush=True)
    elif words[0] == "position":
        moves = words[words.index("moves") + 1 :] if "moves" in words else []
        board = chess.Board() if words[1] == "startpos" else chess.Board(" ".join(words[2:8]))
        for uci in moves:
            board.push_uci(uci)
    elif words[0] == "go":
        move = next(iter(board.legal_moves))
        print(f"info depth 1 score cp 12 pv {move.uci()}\nbestmove {move.uci()}", flush=True)
    elif words[0] == "quit":
        break
