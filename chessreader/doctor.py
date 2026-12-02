"""Setup checks you run from the command line: is the engine plugged in, does the AI key work.

python run.py doctor          # everything, no game needed
python run.py engine check    # does the configured engine meet the contract?
python run.py ai check        # one test sentence from the configured AI
python run.py ai models       # the models your key can use
"""

from __future__ import annotations

import importlib.util
import socket
import sys

import ai
from engines import EngineError, load_engine
from engines.check import check_engine, passed, report

from .settings import Settings, resolve_path

SAMPLE_FACTS = (
    "Situation: the player (White) just made a blunder.\nMove played: 1. h3\n"
    "Engine's best move instead: Kf2\nOpponent's strongest reply now: Nc2+ Ke2 Nxa1\n"
    "Tactic on the board: Nc2+: the knight attacks the rook on a1 and the king on e1 at once"
)


def _engine_source(settings: Settings) -> str:
    e = settings.engine
    return {"python": f"python plugin {e.plugin}", "uci": f"UCI program {e.path}"}.get(e.kind, "Stockfish")


def cmd_engine(settings: Settings, action: str = "check", time_s: float = 0.3) -> int:
    e = settings.engine
    print(f"config.yaml asks for: {_engine_source(settings)}")
    try:
        engine = load_engine(e.kind, e.path, e.plugin, dict(e.options))
    except EngineError as exc:
        print(f"\n  FAIL  {exc}")
        return 1
    try:
        if action == "info":
            print(f"Engine: {engine.name}")
            return 0
        checks = check_engine(engine, time_s)
        print(report(engine, checks))
        return 0 if passed(checks) else 1
    finally:
        engine.close()


def _connect(settings: Settings) -> ai.ChatClient | None:
    a = settings.ai
    client, why = ai.connect(a.provider, a.model, a.review_model, a.base_url, a.timeout_s)
    if client is None:
        print(f"AI is off: {why}")
        print("\nThe quickest way on: a free Gemini key from https://aistudio.google.com/apikey,")
        print("pasted into .env as GEMINI_API_KEY=...  (copy .env.example to .env first)")
    return client


def cmd_ai(settings: Settings, action: str = "check") -> int:
    client = _connect(settings)
    if client is None:
        return 1
    try:
        if action == "models":
            print("\n".join(client.models()))
            return 0
        from coach.coach import LIVE_SYSTEM

        print(f"Asking {client.label} to word one engine verdict...\n")
        text = client.chat(LIVE_SYSTEM, SAMPLE_FACTS, max_tokens=600)
        print(f"  {text}\n\n  PASS  answered in {client.last_latency_s:.1f}s")
        return 0
    except ai.AiError as exc:
        print(f"  FAIL  {exc}")
        return 1


def _reachable(host: str, port: int, timeout_s: float = 1.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout_s):
            return True
    except OSError:
        return False


def cmd_doctor(settings: Settings) -> int:
    rows: list[tuple[str, str, str]] = []  # (mark, what, detail)

    v = sys.version_info
    rows.append(("PASS" if v >= (3, 12) else "FAIL", "Python 3.12 or newer", f"{v.major}.{v.minor}.{v.micro}"))

    missing = [
        m for m in ("cv2", "chess", "numpy", "pydantic", "yaml", "requests") if importlib.util.find_spec(m) is None
    ]
    rows.append(("FAIL" if missing else "PASS", "camera packages", f"missing: {', '.join(missing)}" if missing else ""))
    missing = [m for m in ("fastapi", "uvicorn", "PIL") if importlib.util.find_spec(m) is None]
    rows.append(("FAIL" if missing else "PASS", "coach packages", f"missing: {', '.join(missing)}" if missing else ""))
    if importlib.util.find_spec("ultralytics") is None:
        rows.append(("WARN", "YOLO (promotion piece)", "not installed: promotions default to a queen"))
    elif not resolve_path(settings.pieces.weights).exists():
        rows.append(("WARN", "YOLO (promotion piece)", f"{settings.pieces.weights} is missing"))
    else:
        rows.append(("PASS", "YOLO (promotion piece)", settings.pieces.weights))

    e = settings.engine
    try:
        engine = load_engine(e.kind, e.path, e.plugin, dict(e.options))
        try:
            checks = check_engine(engine, 0.2)
        finally:
            engine.close()
        failed = [c.name for c in checks if not c.ok and c.required]
        detail = engine.name + (f" — failed: {'; '.join(failed)} (run `python run.py engine check`)" if failed else "")
        rows.append(("FAIL" if failed else "PASS", "engine", detail))
    except EngineError as exc:
        rows.append(("FAIL", "engine", str(exc)))

    a = settings.ai
    ai.load_env()
    config, why = ai.resolve(a.provider, a.model, a.review_model, a.base_url)
    if config is None:
        rows.append(("WARN", "AI key", f"{why}. The coach still talks, in template sentences"))
    else:
        rows.append(("PASS", "AI key", f"{config.provider.label} · {config.model} (test it: python run.py ai check)"))

    cam = settings.camera
    if _reachable(cam.host, cam.http_port):
        rows.append(("PASS", "camera", f"{cam.host} answers"))
    else:
        rows.append(
            ("WARN", "camera", f"{cam.host} doesn't answer. Fine for replay mode; for a live game join its Wi-Fi")
        )

    width = max(len(what) for _, what, _ in rows)
    print("\n".join(f"  {mark}  {what.ljust(width)}  {detail}".rstrip() for mark, what, detail in rows))
    failed_rows = [what for mark, what, _ in rows if mark == "FAIL"]
    print()
    if failed_rows:
        print(f"Fix first: {', '.join(failed_rows)}.")
        return 1
    print("Ready. No camera yet? Try: python run.py coach --replay coach/data/demo2_sicilian.pgn --player black")
    return 0
