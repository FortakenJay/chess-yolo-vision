"""Does an engine meet the contract? `python run.py engine check` runs this on yours.

Each check is a position with an answer no sane engine gets wrong. They catch the mistakes that
break a new engine in this app: scores seen from the wrong side, illegal moves, a changed board,
and thinking long past the time budget.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import chess

from .base import Engine, Line

WHITE_QUEEN_UP = "4k3/8/8/8/8/8/8/3QK3"  # White has a queen more
BLACK_QUEEN_UP = "3qk3/8/8/8/8/8/8/4K3"
WHITE_MATES = "6k1/5ppp/8/8/8/8/8/R6K w - - 0 1"  # Ra8#
BLACK_MATES = "r6k/8/8/8/8/8/5PPP/6K1 b - - 0 1"  # ...Ra1#
MIDDLEGAME = "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3"


@dataclass
class Check:
    name: str
    ok: bool
    detail: str = ""
    required: bool = True  # a failed optional check is a warning: the app still works

    @property
    def mark(self) -> str:
        return "PASS" if self.ok else ("FAIL" if self.required else "WARN")


def _white_score(line: Line) -> int:
    """One number for White: mates count as very large."""
    if line.mate is not None:
        return 100_000 if line.mate > 0 else -100_000
    return line.cp or 0


def _legal_pv(board: chess.Board, line: Line) -> str:
    """'' if every move of the line is legal in turn, else what is wrong."""
    if not line.pv:
        return "the line is empty: pv needs at least the move to play"
    b = board.copy(stack=False)
    for i, move in enumerate(line.pv):
        if not isinstance(move, chess.Move):  # a plugin may hand back strings; say so plainly
            return f"pv[{i}] is a {type(move).__name__}, not a chess.Move"  # type: ignore[unreachable]
        if not b.is_legal(move):
            return f"pv[{i}] = {move.uci()} is not legal there"
        b.push(move)
    return ""


def check_engine(engine: Engine, time_s: float = 0.3) -> list[Check]:
    out: list[Check] = []

    def run(fen: str, lines: int = 1) -> tuple[chess.Board, list[Line]]:
        board = chess.Board(fen)
        return board, engine.analyse(board, time_s, lines)

    # 1. answers at all, with a legal line, and leaves the board alone
    board = chess.Board()
    board.push_san("e4")
    before = (board.fen(), list(board.move_stack))
    start = time.monotonic()
    try:
        result = engine.analyse(board, time_s, 1)
    except Exception as exc:
        return [Check("returns an answer", False, f"analyse() raised {type(exc).__name__}: {exc}")]
    took = time.monotonic() - start
    if not isinstance(result, list) or not result or not isinstance(result[0], Line):
        return [Check("returns an answer", False, "analyse() must return a non-empty list of engines.Line")]
    out.append(Check("returns an answer", True, f"{len(result)} line(s) in {took:.2f}s"))
    problem = _legal_pv(board, result[0])
    out.append(Check("its moves are legal", not problem, problem))
    unchanged = (board.fen(), list(board.move_stack)) == before
    out.append(
        Check("leaves the board as it found it", unchanged, "" if unchanged else "push/pop mismatch: use board.copy()")
    )
    budget = time_s * 3 + 1.0
    out.append(
        Check("respects the time budget", took <= budget, f"asked for {time_s}s, took {took:.2f}s", required=False)
    )

    # 2. scores are from White's point of view, whoever is to move
    for label, placement, want_positive in (
        ("White a queen up", WHITE_QUEEN_UP, True),
        ("Black a queen up", BLACK_QUEEN_UP, False),
    ):
        for turn in ("w", "b"):
            try:
                _, lines_ = run(f"{placement} {turn} - - 0 1")
                score = _white_score(lines_[0])
            except Exception as exc:
                out.append(Check(f"score sign: {label}, {turn} to move", False, f"{type(exc).__name__}: {exc}"))
                continue
            ok = score > 200 if want_positive else score < -200
            hint = (
                ""
                if ok
                else (
                    f"got {score:+d} for White. Scores must be from White's point of view; "
                    "if your search scores for the side to move, build lines with Line.for_side_to_move()"
                )
            )
            out.append(Check(f"score sign: {label}, {'White' if turn == 'w' else 'Black'} to move", ok, hint))

    # 3. finds a mate in one for each colour
    for label, fen, move, mate in (("White", WHITE_MATES, "a1a8", 1), ("Black", BLACK_MATES, "a8a1", -1)):
        try:
            board, lines_ = run(fen)
            best = lines_[0]
        except Exception as exc:
            out.append(Check(f"mate in one for {label}", False, f"{type(exc).__name__}: {exc}"))
            continue
        played = best.pv[0].uci() if best.pv else "nothing"
        out.append(
            Check(
                f"mate in one for {label}", played == move, "" if played == move else f"played {played}, {move} is mate"
            )
        )
        out.append(
            Check(
                f"reports it as mate={mate:+d}",
                best.mate == mate,
                "" if best.mate == mate else f"got mate={best.mate}, cp={best.cp}. The coach words mates from `mate`",
                required=False,
            )
        )

    # 4. several lines: distinct first moves, best first for the side to move
    try:
        board, lines_ = run(MIDDLEGAME, 3)
        firsts = [ln.pv[0] for ln in lines_ if ln.pv]
        problems = [p for p in (_legal_pv(board, ln) for ln in lines_) if p]
        scores = [-_white_score(ln) for ln in lines_]  # Black to move: best for Black first
        ok = (
            1 <= len(lines_) <= 3
            and len(set(firsts)) == len(lines_)
            and not problems
            and scores == sorted(scores, reverse=True)
        )
        detail = (
            f"{len(lines_)} of 3 lines"
            if ok
            else (problems[0] if problems else "lines must be distinct and best first")
        )
        out.append(Check("several lines when asked", ok, detail, required=False))
    except Exception as exc:
        out.append(Check("several lines when asked", False, f"{type(exc).__name__}: {exc}", required=False))
    return out


def report(engine: Engine, checks: list[Check]) -> str:
    width = max(len(c.name) for c in checks)
    rows = [f"Engine: {engine.name}", ""]
    rows += [f"  {c.mark}  {c.name.ljust(width)}  {c.detail}".rstrip() for c in checks]
    failed = [c for c in checks if not c.ok and c.required]
    warned = [c for c in checks if not c.ok and not c.required]
    rows.append("")
    if failed:
        rows.append(f"{len(failed)} required check(s) failed. Fix those before playing a game with it.")
    elif warned:
        rows.append(f"It plugs in. {len(warned)} warning(s): the app works, those parts will be rougher.")
    else:
        rows.append("It plugs in. Every check passed.")
    return "\n".join(rows)


def passed(checks: list[Check]) -> bool:
    return all(c.ok for c in checks if c.required)
