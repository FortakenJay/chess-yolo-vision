"""Links into LEAK, the training site (https://chess.jihbinluo.com).

LEAK studies a player's games and drills their weak spots. Two things here point at it: the game
the camera just recorded (LEAK's Board games page adds the PGN file to the player's library), and
the tactic a coach saw the player miss (LEAK drills the player's own positions with that tactic).
Both are plain links: nothing is sent anywhere, and with no `leak.username` in config.yaml there are
no links at all.
"""

from __future__ import annotations

from urllib.parse import quote

from .settings import LeakSettings

# A coach names tactics more finely than LEAK files them: "knight_fork" is LEAK's "fork".
_LEAK_MOTIFS = (
    "hanging_piece",
    "fork",
    "pin",
    "skewer",
    "discovered_attack",
    "back_rank",
    "missed_mate",
)


def leak_motif(tag: str | None) -> str | None:
    """LEAK's name for a tactic tag, or None when LEAK has no drill for it.

    'knight_fork' -> 'fork', 'missed_queen_fork' -> 'missed_fork', 'back_rank_mate' -> 'back_rank'.
    """
    if not tag:
        return None
    if tag == "missed_mate":
        return tag
    missed = tag.startswith("missed_")
    core = tag[len("missed_") :] if missed else tag
    if core.endswith("_fork"):
        core = "fork"
    elif core == "back_rank_mate":
        core = "back_rank"
    if core not in _LEAK_MOTIFS or core == "missed_mate":
        return None
    return f"missed_{core}" if missed else core


def _base(leak: LeakSettings) -> str | None:
    if not leak.username.strip() or not leak.url.strip():
        return None
    return leak.url.rstrip("/")


def import_url(leak: LeakSettings) -> str | None:
    """LEAK's Board games page: upload a recorded game's PGN and it joins the player's library."""
    base = _base(leak)
    return f"{base}/import/{quote(leak.username.strip().lower())}" if base else None


def review_url(leak: LeakSettings) -> str | None:
    """Where to paste a recorded game's PGN for a move-by-move review."""
    base = _base(leak)
    return f"{base}/review/{quote(leak.username.strip().lower())}" if base else None


def drill_url(leak: LeakSettings, tag: str | None = None) -> str | None:
    """LEAK's drill of the player's own mistakes, narrowed to one tactic when LEAK knows it."""
    base = _base(leak)
    if not base:
        return None
    url = f"{base}/drill/{quote(leak.username.strip().lower())}?order=worst"
    motif = leak_motif(tag)
    return f"{url}&motif={motif}" if motif else url
