"""Tiered move confirmation.

Tier 1: the best move clearly beats the runner-up -> accept.
Tier 2: re-read a few more still frames and average the scores.
Tier 3: ask an AI model that reads images to pick from the top 3 (off unless ai.check_unsure_moves).
Tier 4: ask the player.

The engine is never used to decide which move was played.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from enum import IntEnum

import chess
import cv2
import numpy as np

from ai import AiError, ChatClient, connect

from .matcher import Candidate, MatchResult
from .settings import AiSettings

logger = logging.getLogger(__name__)


class Tier(IntEnum):
    AUTO = 1
    VOTE = 2
    LLM = 3
    USER = 4


@dataclass
class ConfirmSettings:
    min_score: float = 500.0  # best move must explain at least this much change
    t1_margin: float = 1500.0  # best minus runner-up for auto-accept
    t2_margin: float = 800.0  # same, after averaging the re-reads
    max_unexplained: float = 0.35  # share of the change in piece-sized blobs the best move leaves unexplained
    max_off_board: float = 3000.0  # more change than this in blobs beyond the board edge = a hand is there
    wait_off_board: float = 1000.0  # when no move fits, this much beyond the edge = a sleeve resting; wait, don't ask
    min_end_ratio: float = 0.75  # where a piece clearly contrasts with its square, both ends of the move
    clear_end_q: float = 0.45  # must change at least this share of the expected rate (q_in >= clear_end_q)
    vote_frames: int = 3  # extra still frames to read in tier 2


def ends_ok(cand: Candidate, cfg: ConfirmSettings) -> bool:
    """Both ends of the move changed as much as their contrast says they must.

    A sleeve resting over one corner square can look like a piece arriving there, but the square
    the piece supposedly left stays as it was. Black-on-dark ends are allowed to stay faint.
    """
    return all(
        ratio >= cfg.min_end_ratio
        for ratio, q in ((cand.left_ratio, cand.left_q), (cand.arrived_ratio, cand.arrived_q))
        if q >= cfg.clear_end_q
    )


def tier1_ok(result: MatchResult, cfg: ConfirmSettings) -> bool:
    best = result.best
    return (
        best is not None
        and best.score >= cfg.min_score
        and result.margin >= cfg.t1_margin
        and result.unexplained <= cfg.max_unexplained
        and result.off_board <= cfg.max_off_board
        and ends_ok(best, cfg)
    )


def average_results(results: list[MatchResult]) -> MatchResult:
    """Combine several reads of the same position change by averaging each move's score."""
    totals: dict[chess.Move, list[Candidate]] = {}
    for result in results:
        for cand in result.candidates:
            totals.setdefault(cand.move, []).append(cand)
    merged = []
    for move, cands in totals.items():
        merged.append(
            Candidate(
                move=move,
                score=float(np.mean([c.score for c in cands])),
                mask_px=float(np.mean([c.mask_px for c in cands])),
                explained=float(np.mean([c.explained for c in cands])),
                left=float(np.mean([c.left for c in cands])),
                arrived=float(np.mean([c.arrived for c in cands])),
                left_ratio=float(np.mean([c.left_ratio for c in cands])),
                arrived_ratio=float(np.mean([c.arrived_ratio for c in cands])),
                left_q=float(np.mean([c.left_q for c in cands])),
                arrived_q=float(np.mean([c.arrived_q for c in cands])),
            )
        )
    merged.sort(key=lambda c: c.score, reverse=True)
    total = float(np.mean([r.total_change for r in results]))
    out = MatchResult(merged, total, notes=[f"averaged {len(results)} reads"])
    if merged:
        out.margin = merged[0].score - (merged[1].score if len(merged) > 1 else 0.0)
        out.unexplained = float(np.mean([r.unexplained for r in results]))
        out.off_board = float(np.mean([r.off_board for r in results]))
        out.is_promotion = merged[0].move.promotion is not None
    return out


def tier2_ok(result: MatchResult, cfg: ConfirmSettings) -> bool:
    best = result.best
    return (
        best is not None
        and best.score >= cfg.min_score
        and result.margin >= cfg.t2_margin
        and result.unexplained <= cfg.max_unexplained
        and result.off_board <= cfg.max_off_board
        and ends_ok(best, cfg)
    )


class LlmJudge:
    """Tier 3: show before/after photos and the top candidates to an AI model that reads images.

    Uses the same provider and key as the coach (config.yaml `ai`, key in .env). It may only pick
    from the candidates it is given; any other answer is ignored and the player is asked instead.
    """

    SYSTEM = "You compare two photos of a chess board. Reply with exactly one UCI move from the list, nothing else."

    def __init__(self, client: ChatClient | None) -> None:
        self.client = client

    @classmethod
    def from_settings(cls, settings: AiSettings) -> LlmJudge:
        client, why = connect(settings.provider, settings.model, settings.review_model, settings.base_url, 30.0)
        if client is None:
            logger.info("Tier 3 (AI check) off: %s", why)
        return cls(client)

    @property
    def available(self) -> bool:
        return self.client is not None

    @staticmethod
    def _jpeg(image: np.ndarray) -> bytes:
        ok, buf = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 90])
        if not ok:
            raise ValueError("couldn't encode image")
        return buf.tobytes()

    def choose(
        self,
        board: chess.Board,
        before: np.ndarray,
        after: np.ndarray,
        candidates: list[chess.Move],
        orientation_note: str,
    ) -> chess.Move | None:
        if self.client is None or not candidates:
            return None
        listed = "\n".join(f"- {m.uci()} ({board.san(m)})" for m in candidates)
        question = (
            "The first photo is BEFORE the move, the second is AFTER it. "
            f"A camera watches a physical chess board. {orientation_note}\n"
            f"Position before the move (FEN): {board.fen()}\n"
            f"{'White' if board.turn else 'Black'} was to move. Candidate moves:\n{listed}\n\n"
            "Which of these moves was played?"
        )
        try:
            text = self.client.chat(
                self.SYSTEM, question, images=[self._jpeg(before), self._jpeg(after)], max_tokens=600, temperature=0
            )
        except AiError as exc:
            logger.warning("Tier 3: %s", exc)
            return None
        by_uci = {m.uci(): m for m in candidates}
        answer = text.split()[0].strip(".,`'\"").lower() if text else ""
        if answer not in by_uci:
            logger.warning("Tier 3: answer %r isn't one of %s; ignoring it", text[:40], list(by_uci))
            return None
        logger.info("Tier 3: model picked %s", answer)
        return by_uci[answer]
