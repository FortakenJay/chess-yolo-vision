"""The coach's command line. `python run.py coach ...` is the same thing.

python run.py coach                      # server on :8000 (the camera posts here; the e-paper polls here)
python run.py coach --replay coach/data/demo2_sicilian.pgn --player black    # no camera: feed a demo game
python -m coach replay game.pgn --url http://localhost:8000    # feed a running server over HTTP
"""

from __future__ import annotations

import argparse
import logging
import socket
import threading
from pathlib import Path

import ai

from .config import Settings
from .judge import Judge
from .memory import Memory
from .replay import HttpFeed, replay
from .service import CoachService

logger = logging.getLogger("coach")


def build_service(settings: Settings) -> CoachService:
    judge = Judge.from_settings(settings.engine, settings.engine_time_s)
    a = settings.ai
    llm, why_off = ai.connect(a.provider, a.model, a.review_model, a.base_url, a.timeout_s)
    if llm is None:
        logger.warning("AI off (%s). The coach still talks, in template sentences", why_off)
    else:
        logger.info("AI: %s", llm.label)
    return CoachService(settings, judge, llm, Memory(settings.db_path))


def lan_ip() -> str:
    """This laptop's address on the network it uses (the hotspot); nothing is sent."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 80))  # TEST-NET address: picks the route, sends no packet
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def cmd_serve(args: argparse.Namespace, settings: Settings) -> int:
    import uvicorn

    from engines import EngineError

    from .server import create_app

    try:
        service = build_service(settings)
    except EngineError as exc:
        logger.error("%s", exc)
        return 1
    if args.replay:
        threading.Thread(
            target=replay,
            args=(Path(args.replay), service, args.interval, args.noise, args.player),
            name="replay",
            daemon=True,
        ).start()
    app = create_app(service, on_shutdown=service.engine.close)
    logger.info("Web page: http://localhost:%d", args.port)
    logger.info('E-paper config.h: COACH_HOST "%s" (or "%s"), COACH_PORT %d', lan_ip(), socket.gethostname(), args.port)
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")
    return 0


def cmd_replay(args: argparse.Namespace, _settings: Settings) -> int:
    replay(Path(args.pgn), HttpFeed(args.url), args.interval, args.noise, args.player)
    return 0


def main(argv: list[str] | None = None, config: str | Path | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s", datefmt="%H:%M:%S"
    )
    p = argparse.ArgumentParser(prog="python run.py coach", description="Pawnder, an over-the-board chess coach")
    sub = p.add_subparsers(dest="cmd")

    s = sub.add_parser("serve", help="run the coach server (the default)")
    s.add_argument("--host", default="0.0.0.0", help="0.0.0.0 so the ESP32 can reach it on the hotspot")
    s.add_argument("--port", type=int, default=8000)
    s.add_argument("--replay", help="also feed this PGN in-process")

    r = sub.add_parser("replay", help="feed a PGN to a running server over HTTP")
    r.add_argument("pgn")
    r.add_argument("--url", default="http://localhost:8000")

    for q in (s, r):
        q.add_argument("--interval", type=float, default=4.0, help="seconds between moves")
        q.add_argument("--noise", type=float, default=0.0, help="chance of a misread before each move")
        q.add_argument("--player", choices=("white", "black", "both"), help="side to coach (default: config.yaml)")

    argv = list(argv or [])
    if not argv or argv[0] not in ("serve", "replay", "-h", "--help"):
        argv = ["serve", *argv]  # `run.py coach --replay x.pgn` means serve
    args = p.parse_args(argv)
    settings = Settings.load(config) if config else Settings.load()
    return {"serve": cmd_serve, "replay": cmd_replay}[args.cmd](args, settings)


if __name__ == "__main__":
    import sys

    raise SystemExit(main(sys.argv[1:]))
