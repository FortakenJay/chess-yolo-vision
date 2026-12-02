"""Redraw the README's camera and Board-window figures from a recorded session.

    python tools/make_figures.py sessions/20261017_104913 --ply 9

Runs the recording through the live pipeline until `--ply` moves have been read, then saves the two
windows exactly as `play` draws them: docs/media/fig1-camera.jpg and docs/media/fig2-board.jpg.
Sessions are not in git (they are every frame of a game), so this runs where one was recorded.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from types import SimpleNamespace

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chessreader.engine import to_analysis
from chessreader.play import render_board, render_camera
from chessreader.replay import _calibration_for, _game_start_index, frames_from
from chessreader.session import GameSession, SessionHooks
from chessreader.settings import PROJECT_DIR, load_settings
from engines import load_engine


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("session", type=Path)
    parser.add_argument("--ply", type=int, default=9, help="stop once this many moves were read")
    parser.add_argument("--out", type=Path, default=PROJECT_DIR / "docs" / "media")
    args = parser.parse_args()

    settings = load_settings()
    settings.storage.exports_dir = str(args.session / "replay")
    frames = list(frames_from(args.session))
    start = _game_start_index(frames)
    session = GameSession(settings, _calibration_for(args.session, frames[start][0], settings), SessionHooks())
    error = session.start_game(frames[start][0])
    if error:
        raise SystemExit(error)

    image = frames[start][0]
    for image, ts, _ in frames[start + 1 :]:
        session.process(image, ts)
        if len(session.moves) >= args.ply:
            break
    print(f"Read {len(session.moves)} moves: {' '.join(m.san for m in session.moves)}")

    e = settings.engine
    engine = load_engine(e.kind, e.path, e.plugin, dict(e.options))
    try:
        session.analysis = to_analysis(session.board, engine.analyse(session.board, 1.0, e.multipv))
    finally:
        engine.close()

    args.out.mkdir(parents=True, exist_ok=True)
    live = SimpleNamespace(connected=True, fps=1.2)  # what the status line shows on the real camera
    cv2.imwrite(
        str(args.out / "fig1-camera.jpg"), render_camera(session, image, live, {}), [cv2.IMWRITE_JPEG_QUALITY, 88]
    )
    cv2.imwrite(
        str(args.out / "fig2-board.jpg"), render_board(session, image, settings), [cv2.IMWRITE_JPEG_QUALITY, 88]
    )
    print(f"Saved {args.out / 'fig1-camera.jpg'} and {args.out / 'fig2-board.jpg'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
