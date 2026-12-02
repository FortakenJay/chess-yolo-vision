"""The engine socket: Stockfish, any UCI program, or an engine you wrote in Python.

Start with base.py (the contract, one page), then example_engine.py (a full engine to read),
then my_engine.py (the file you edit).
"""

from .base import Engine, EngineError, Line
from .loader import load_engine
from .uci import UciEngine, find_stockfish

__all__ = ["Engine", "EngineError", "Line", "UciEngine", "find_stockfish", "load_engine"]
