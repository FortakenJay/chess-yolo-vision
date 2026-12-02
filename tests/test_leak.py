"""Links into LEAK: off unless a username is set, and tactic names mapped to LEAK's own."""

import logging

import chess
import pytest

from chessreader.leak import drill_url, import_url, leak_motif, review_url
from chessreader.play import point_to_leak
from chessreader.settings import LeakSettings
from chessreader.storage import GameRecord


@pytest.mark.parametrize(
    ("tag", "motif"),
    [
        ("knight_fork", "fork"),
        ("queen_fork", "fork"),
        ("missed_knight_fork", "missed_fork"),
        ("pin", "pin"),
        ("missed_pin", "missed_pin"),
        ("skewer", "skewer"),
        ("discovered_attack", "discovered_attack"),
        ("hanging_piece", "hanging_piece"),
        ("back_rank_mate", "back_rank"),
        ("missed_back_rank_mate", "missed_back_rank"),
        ("missed_mate", "missed_mate"),
        ("allowed_mate", None),  # LEAK has no drill for it
        ("", None),
        (None, None),
    ],
)
def test_a_coachs_tactic_names_become_leaks(tag, motif):
    assert leak_motif(tag) == motif


def test_no_username_means_no_links():
    off = LeakSettings()
    assert review_url(off) is None
    assert import_url(off) is None
    assert drill_url(off, "knight_fork") is None


def test_links_point_at_the_players_own_pages():
    leak = LeakSettings(url="https://chess.jihbinluo.com/", username=" SakenEtAl ")
    assert review_url(leak) == "https://chess.jihbinluo.com/review/sakenetal"
    assert import_url(leak) == "https://chess.jihbinluo.com/import/sakenetal"
    assert drill_url(leak, "knight_fork") == "https://chess.jihbinluo.com/drill/sakenetal?order=worst&motif=fork"
    assert drill_url(leak, "allowed_mate") == "https://chess.jihbinluo.com/drill/sakenetal?order=worst"
    assert drill_url(leak) == "https://chess.jihbinluo.com/drill/sakenetal?order=worst"


def test_after_a_game_the_log_says_where_to_add_it(tmp_path, caplog):
    record = GameRecord(tmp_path)
    with caplog.at_level(logging.INFO):
        point_to_leak(record, "https://chess.jihbinluo.com/import/sakenetal")
    assert "LEAK library" not in caplog.text  # no moves: nothing to add

    record.add_move(chess.Move.from_uci("e2e4"), 1, 0)
    with caplog.at_level(logging.INFO):
        point_to_leak(record, "https://chess.jihbinluo.com/import/sakenetal")
    assert "Add it to your LEAK library: https://chess.jihbinluo.com/import/sakenetal" in caplog.text
    assert str(record.path) in caplog.text
