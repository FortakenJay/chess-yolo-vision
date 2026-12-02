"""Build the engine config.yaml asks for.

kind: stockfish   find Stockfish on this computer (or use `path`)
kind: uci         run the UCI program at `path` (yours, or any other)
kind: python      import the class named in `plugin`, e.g. engines.my_engine:MyEngine
"""

from __future__ import annotations

import importlib
import logging

from .base import Engine, EngineError
from .uci import UciEngine, find_stockfish

logger = logging.getLogger(__name__)

KINDS = ("stockfish", "uci", "python")


def load_plugin(plugin: str) -> Engine:
    """Import `package.module:ClassName` and build it."""
    module_name, _, class_name = plugin.partition(":")
    if not module_name or not class_name:
        raise EngineError(
            f"engine.plugin is {plugin!r}. It should look like engines.my_engine:MyEngine (module, colon, class name)"
        )
    try:
        module = importlib.import_module(module_name)
    except Exception as exc:
        raise EngineError(f"Couldn't import {module_name} ({type(exc).__name__}: {exc})") from exc
    cls = getattr(module, class_name, None)
    if cls is None:
        raise EngineError(f"{module_name} has no class called {class_name}")
    try:
        engine = cls()
    except Exception as exc:
        raise EngineError(f"{class_name}() failed to start ({type(exc).__name__}: {exc})") from exc
    if not callable(getattr(engine, "analyse", None)):
        raise EngineError(f"{class_name} has no analyse(board, time_s, lines) method. See engines/base.py")
    return engine


def load_engine(kind: str = "stockfish", path: str = "", plugin: str = "", options: dict | None = None) -> Engine:
    """The engine for these settings. Raises EngineError with a message that says what to fix."""
    kind = (kind or "stockfish").lower()
    if kind == "python":
        engine = load_plugin(plugin)
    elif kind == "uci":
        if not path:
            raise EngineError("engine.kind is uci but engine.path is empty. Set it to your engine program")
        engine = UciEngine(path, options)
    elif kind == "stockfish":
        found = find_stockfish(path)
        if found is None:
            raise EngineError(
                f"Stockfish not found (engine.path is {path!r}, none on PATH either). Install it "
                "(macOS: brew install stockfish, Linux: apt install stockfish) or set engine.path"
            )
        engine = UciEngine(found, options)
    else:
        raise EngineError(f"engine.kind is {kind!r}. Use one of: {', '.join(KINDS)}")
    logger.info("Engine ready: %s", engine.name)
    return engine
