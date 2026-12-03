"""The command line: `python run.py <command>`.

python run.py doctor                 # is this computer set up?
python run.py play --start           # find the board and track a game (the default command)
python run.py engine check           # does the engine in config.yaml plug in?
python run.py engine analyse         # watch that engine judge a game, no camera needed
python run.py ai check               # does the AI key work?
python run.py replay sessions/<folder> --pgn game.pgn
python run.py check | calibrate | view | record
python run.py coach                  # only where a coach/ folder exists (Pawnder)
"""

from __future__ import annotations

import argparse
import importlib.util
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from .calibration import Calibration, CalibrationError, load_reference, run_calibration
from .display import RED, draw_grid, draw_hud, draw_quad
from .settings import DEFAULT_CONFIG, Settings, load_settings, resolve_path
from .stream import CameraControl, CameraUnreachableError, FrameGrabber, bypass_proxy, check_camera_network

logger = logging.getLogger("chessreader")

RAW_WINDOW = "Camera"
BOARD_WINDOW = "Board"


def setup_logging(settings: Settings) -> Path:
    log_dir = resolve_path(settings.logging.dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"run_{datetime.now():%Y%m%d_%H%M%S}.log"
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    console = logging.StreamHandler()
    console.setLevel(settings.logging.level.upper())
    console.setFormatter(fmt)
    file = logging.FileHandler(log_file, encoding="utf-8")
    file.setLevel(logging.DEBUG)
    file.setFormatter(fmt)
    root = logging.getLogger()
    root.setLevel(logging.DEBUG)
    root.handlers[:] = [console, file]
    for noisy in ("urllib3", "requests"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    return log_file


def prepare_camera(settings: Settings) -> bool:
    """Check the network and push sensor settings. Returns False if the camera is unreachable."""
    cam = settings.camera
    bypass_proxy(cam.host)
    try:
        check_camera_network(cam.host, cam.http_port, cam.connect_timeout_s)
    except CameraUnreachableError as exc:
        logger.error("%s", exc)
        return False
    if cam.apply_controls:
        try:
            CameraControl(cam).apply()
        except Exception as exc:  # camera settings are best effort; the stream may still work
            logger.warning("Couldn't apply camera settings: %s", exc)
    return True


def load_calibration(settings: Settings) -> Calibration | None:
    return Calibration.load_saved(resolve_path(settings.calibration.dir))


def rotate_saved(cal: Calibration, settings: Settings) -> Calibration:
    """Turn the top-down view 90 deg clockwise and re-save it with its reference images."""
    directory = resolve_path(settings.calibration.dir)
    raw, _, _ = load_reference(directory)
    rotated = cal.rotated(1)
    rotated.save(directory, raw, settings.calibration.canny_low, settings.calibration.canny_high)
    return rotated


def save_snapshot(settings: Settings, raw: np.ndarray, warped: np.ndarray | None) -> None:
    directory = resolve_path(settings.view.captures_dir)
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    cv2.imwrite(str(directory / f"{stamp}_raw.png"), raw)
    if warped is not None:
        cv2.imwrite(str(directory / f"{stamp}_board.png"), warped)
    logger.info("Snapshot saved: %s", directory / f"{stamp}_*.png")


def cmd_check(settings: Settings) -> int:
    if not prepare_camera(settings):
        return 1
    try:
        status = CameraControl(settings.camera).status()
        logger.info("Camera status: %s", {k: status.get(k) for k in ("framesize", "quality", "vflip", "hmirror")})
    except Exception as exc:
        logger.warning("Couldn't read camera status: %s", exc)
    grabber = FrameGrabber.for_camera(settings.camera).start()
    try:
        first = grabber.wait_for_frame(timeout=10)
        if first is None:
            logger.error("Connected to the camera but got no frames from %s", settings.camera.stream_url)
            return 1
        h, w = first.image.shape[:2]
        t0, last = time.monotonic(), first.index
        while time.monotonic() - t0 < 3:
            frame = grabber.wait_for_frame(last, timeout=3)
            if frame is None:
                break
            last = frame.index
        logger.info("Stream OK: %dx%d, %.1f fps (%d frames in 3 s)", w, h, grabber.fps, last - first.index)
        return 0
    finally:
        grabber.stop()


def cmd_view(settings: Settings, force_calibrate: bool) -> int:
    if not prepare_camera(settings):
        logger.info("Will keep retrying in the background. Press Q in the window to quit.")
    grabber = FrameGrabber.for_camera(settings.camera).start()
    cal = None if force_calibrate else load_calibration(settings)
    try:
        if cal is None:
            cal = run_calibration(grabber, settings.calibration, settings.view.show_labels)
            if cal is None:
                logger.info("Calibration cancelled.")
                return 1
        else:
            logger.info(
                "Loaded %s calibration from %s (created %s)", cal.method, settings.calibration.dir, cal.created_at
            )

        cv2.namedWindow(RAW_WINDOW, cv2.WINDOW_NORMAL)
        cv2.namedWindow(BOARD_WINDOW, cv2.WINDOW_NORMAL)
        last_index = -1
        raw = warped = None
        while True:
            frame = grabber.wait_for_frame(last_index, timeout=0.5)
            if frame is not None:
                last_index = frame.index
                raw = frame.image
                h, w = raw.shape[:2]
                vis = raw.copy()
                draw_quad(vis, cal.outer_corners)
                status = "live" if grabber.connected else "RECONNECTING"
                draw_hud(
                    vis,
                    [f"{w}x{h}  {grabber.fps:.1f} fps  {status}", "Q quit  C recalibrate  O rotate board  P snapshot"],
                )
                cv2.imshow(RAW_WINDOW, vis)
                try:
                    warped = cal.warp(raw)
                    board = warped.copy()
                    draw_grid(board, settings.view.show_labels)
                except CalibrationError as exc:
                    warped = None
                    board = np.zeros((cal.warp_size, cal.warp_size, 3), np.uint8)
                    draw_hud(board, [str(exc)[:60], "Press C to recalibrate"], color=RED)
                cv2.imshow(BOARD_WINDOW, board)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or cv2.getWindowProperty(BOARD_WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                return 0
            if key == ord("c"):
                new = run_calibration(grabber, settings.calibration, settings.view.show_labels)
                cal = new or cal
            elif key == ord("o"):
                cal = rotate_saved(cal, settings)
                logger.info("Board view rotated 90 deg clockwise")
            elif key == ord("p") and raw is not None:
                save_snapshot(settings, raw, warped)
    finally:
        grabber.stop()
        cv2.destroyAllWindows()


def cmd_record(settings: Settings) -> int:
    """Write the newest frame at a fixed rate so playback runs in real time."""
    if not prepare_camera(settings):
        return 1
    grabber = FrameGrabber.for_camera(settings.camera).start()
    first = grabber.wait_for_frame(timeout=10)
    if first is None:
        logger.error("No frames from the camera.")
        grabber.stop()
        return 1

    directory = resolve_path(settings.record.dir)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"game_{datetime.now():%Y%m%d_%H%M%S}.mp4"
    h, w = first.image.shape[:2]
    fps = settings.record.fps
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter.fourcc(*"mp4v"), fps, (w, h))
    logger.info("Recording %dx%d at %.0f fps to %s. Press Q to stop.", w, h, fps, path)

    cv2.namedWindow(RAW_WINDOW, cv2.WINDOW_NORMAL)
    written, start = 0, time.monotonic()
    try:
        while True:
            frame = grabber.latest()
            if frame is not None and frame.image.shape[:2] == (h, w):
                writer.write(frame.image)
                written += 1
                vis = frame.image.copy()
                draw_hud(vis, [f"REC {written / fps:.0f}s  {grabber.fps:.1f} camera fps", "Q stop"], color=RED)
                cv2.imshow(RAW_WINDOW, vis)
            next_t = start + written / fps
            wait_ms = max(1, int((next_t - time.monotonic()) * 1000))
            if (cv2.waitKey(wait_ms) & 0xFF) == ord("q"):
                break
    finally:
        writer.release()
        grabber.stop()
        cv2.destroyAllWindows()
    logger.info("Saved %s (%d frames, %.0f s)", path, written, written / fps)
    return 0


def cmd_play(settings: Settings, auto_start: bool = False) -> int:
    from .play import run_play

    if not prepare_camera(settings):
        logger.info("Will keep retrying in the background.")
    grabber = FrameGrabber.for_camera(settings.camera).start()
    try:
        return run_play(settings, grabber, auto_start)
    finally:
        grabber.stop()


HAS_COACH = importlib.util.find_spec("coach") is not None  # Pawnder adds a coach/ folder next to this package

COMMANDS = {
    "play": "watch the board and track a game (the default)",
    "doctor": "check this computer is set up: packages, engine, camera",
    "engine": "check that the engine in config.yaml plugs in, or watch it judge a game",
    "ai": "check the AI key, or list the models it can use",
    "replay": "re-read a recorded session and score it against a PGN",
    "check": "camera network and settings, no windows",
    "calibrate": "find the board again, then view",
    "view": "live camera and top-down view",
    "record": "save the live stream to a video file",
}
if HAS_COACH:
    COMMANDS["coach"] = "run the coach: server, web page, e-paper screen"


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    # SUPPRESS: a default here would overwrite a --config given before the command
    common.add_argument("--config", default=argparse.SUPPRESS, help="path to config.yaml")
    parser = argparse.ArgumentParser(
        prog="python run.py", description="A camera that watches a real chess board", parents=[common]
    )
    sub = parser.add_subparsers(dest="command", metavar="command")
    add = {
        name: sub.add_parser(name, help=text, parents=[common]) for name, text in COMMANDS.items() if name != "coach"
    }
    if HAS_COACH:  # its options are parsed by coach/__main__.py
        sub.add_parser("coach", help=COMMANDS["coach"], parents=[common], add_help=False)
    add["play"].add_argument("--start", action="store_true", help="find the board and start the game automatically")
    add["play"].add_argument("--white", help="White's name in the PGN (a LEAK username lets LEAK find your side)")
    add["play"].add_argument("--black", help="Black's name in the PGN")
    add["play"].add_argument("--event", help='the PGN Event, e.g. "Club night"')
    add["play"].add_argument("--board", help="which board this camera watches, e.g. 3")
    add["replay"].add_argument("source", help="a session folder or a video file")
    add["replay"].add_argument("--pgn", help="ground-truth PGN to score against")
    add["replay"].add_argument("--ai", "--llm", dest="ai", action="store_true", help="allow tier 3 (costs API calls)")
    add["engine"].add_argument("action", nargs="?", default="check", choices=["check", "info", "analyse"])
    add["engine"].add_argument(
        "pgn", nargs="?", help="analyse: a game to judge (default: a bundled game with a blunder)"
    )
    add["engine"].add_argument("--time", type=float, default=0.3, help="seconds the engine gets per position")
    add["ai"].add_argument("action", nargs="?", default="check", choices=["check", "models"])
    return parser


def run_setup_command(args: argparse.Namespace, settings: Settings) -> int:
    """doctor, engine, ai: plain answers on the terminal, no log file."""
    from . import doctor

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    if args.command == "engine":
        if args.action == "analyse":
            return doctor.cmd_engine_analyse(settings, args.pgn, args.time)
        return doctor.cmd_engine(settings, args.action, args.time)
    if args.command == "ai":
        return doctor.cmd_ai(settings, args.action)
    return doctor.cmd_doctor(settings)


def apply_players(settings: Settings, args: argparse.Namespace) -> None:
    """`play --white/--black/--event/--board` override config.yaml's storage block for this run."""
    st = settings.storage
    for field in ("white", "black", "event", "board"):
        value = getattr(args, field, None)
        if value:
            setattr(st, field, value.strip())


def run_camera_command(args: argparse.Namespace, settings: Settings) -> int:
    log_file = setup_logging(settings)
    logger.info("Logging to %s", log_file)
    if args.command == "check":
        return cmd_check(settings)
    if args.command == "record":
        return cmd_record(settings)
    if args.command == "play":
        apply_players(settings, args)
        return cmd_play(settings, args.start)
    if args.command == "replay":
        from .replay import run_replay

        summary = run_replay(settings, Path(args.source), Path(args.pgn) if args.pgn else None, args.ai)
        return 0 if summary["wrong_accepts"] == 0 else 2
    return cmd_view(settings, force_calibrate=args.command == "calibrate")


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not any(a in COMMANDS for a in argv) and not any(a in ("-h", "--help") for a in argv):
        argv = ["play", *argv]  # `run.py --start` still means play
    parser = build_parser()
    args, rest = parser.parse_known_args(argv)
    if rest and args.command != "coach":
        parser.error(f"unrecognized arguments: {' '.join(rest)}")
    config = getattr(args, "config", str(DEFAULT_CONFIG))

    if args.command == "coach":
        from coach.__main__ import main as coach_main

        return coach_main(rest, config)
    settings = load_settings(config)
    if args.command in ("doctor", "engine", "ai"):
        return run_setup_command(args, settings)
    return run_camera_command(args, settings)


if __name__ == "__main__":
    sys.exit(main())
