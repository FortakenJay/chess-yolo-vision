"""The engine socket: any engine that meets the contract plugs in, Stockfish or home-made."""

import sys
import time
from pathlib import Path

import chess
import pytest

from chessreader.engine import EngineWorker, to_analysis
from chessreader.main import main
from chessreader.settings import EngineSettings
from engines import Engine, EngineError, Line, UciEngine, load_engine
from engines.check import check_engine, passed
from engines.example_engine import ExampleEngine
from engines.my_engine import MyEngine

TINY_UCI = Path(__file__).parent / "data" / "tiny_uci_engine.py"
FORK = "4k3/8/8/8/3n4/8/7P/R3K3 w Q - 0 1"  # White to move; h3?? allows Nc2+ winning the rook


@pytest.mark.parametrize("engine_class", [ExampleEngine, MyEngine])
def test_shipped_python_engines_meet_the_contract(engine_class):
    checks = check_engine(engine_class(), time_s=0.2)
    assert passed(checks), [f"{c.name}: {c.detail}" for c in checks if not c.ok]


def test_the_template_is_loaded_by_name_from_config():
    engine = load_engine("python", plugin="engines.my_engine:MyEngine")
    assert engine.name == "MyEngine 0.1"


@pytest.mark.parametrize(
    ("kwargs", "says"),
    [
        ({"kind": "python", "plugin": "engines.my_engine"}, "module, colon, class name"),
        ({"kind": "python", "plugin": "engines.nowhere:Nope"}, "Couldn't import"),
        ({"kind": "python", "plugin": "engines.my_engine:Nope"}, "no class called Nope"),
        ({"kind": "uci", "path": ""}, "engine.path is empty"),
        ({"kind": "uci", "path": "/nowhere/engine"}, "No engine program"),
        ({"kind": "quantum"}, "Use one of"),
    ],
)
def test_a_wrong_setting_says_what_to_fix(kwargs, says):
    with pytest.raises(EngineError, match=says):
        load_engine(**kwargs)


def test_side_to_move_scores_become_white_scores():
    black_to_move = chess.Board("4k3/8/8/8/8/8/8/3QK3 b - - 0 1")
    move = next(iter(black_to_move.legal_moves))
    line = Line.for_side_to_move(black_to_move, [move], cp=-900)  # bad for Black, the mover
    assert line.cp == 900  # so good for White
    assert Line.for_side_to_move(black_to_move, [move], mate=2).mate == -2  # Black mates in 2


class WrongSide(Engine):
    """The classic bug: scores from the mover's side handed over as if they were White's."""

    name = "wrong side"

    def analyse(self, board, time_s, lines=1):
        white_up = sum(len(board.pieces(chess.QUEEN, c)) * (1 if c else -1) for c in chess.COLORS) * 900
        return [Line([next(iter(board.legal_moves))], cp=white_up if board.turn else -white_up)]


def test_the_checker_catches_scores_from_the_wrong_side():
    checks = check_engine(WrongSide(), time_s=0.05)
    failed = [c.name for c in checks if not c.ok and c.required]
    assert not passed(checks)
    assert "score sign: White a queen up, Black to move" in failed


def test_a_uci_engine_with_no_options_still_runs():
    engine = UciEngine([sys.executable, str(TINY_UCI)], options={"Hash": 64})  # it has no Hash: ignored
    try:
        assert engine.name == "Tiny UCI"
        board = chess.Board()
        lines = engine.analyse(board, 0.05, lines=3)  # no MultiPV: one line comes back
        assert len(lines) == 1
        assert lines[0].cp == 12
        assert board.is_legal(lines[0].pv[0])
    finally:
        engine.close()


def test_board_window_analysis_comes_from_any_engine():
    board = chess.Board()
    analysis = to_analysis(board, ExampleEngine().analyse(board, 0.1, 2))
    assert analysis.best_move in {board.san(m) for m in board.legal_moves}
    assert len(analysis.lines) == 2
    assert analysis.eval_text[0] in "+-"

    got = []
    worker = EngineWorker(EngineSettings(think_time_s=0.05, multipv=1), factory=ExampleEngine)
    worker.listeners.append(got.append)
    worker.start()
    worker.submit(board)
    deadline = time.time() + 10
    while not got and time.time() < deadline:
        time.sleep(0.02)
    worker.stop()
    assert got and got[0].fen == board.fen()
    assert worker.name == ExampleEngine.name


def test_a_broken_plugin_turns_analysis_off_instead_of_crashing(caplog):
    worker = EngineWorker(EngineSettings(kind="python", plugin="engines.nowhere:Nope")).start()
    worker.stop()
    assert worker.name is None
    assert "analysis off" in caplog.text


def test_the_coach_judges_with_a_home_made_engine():
    """No Stockfish involved: Woodpusher sees the knight fork, so the coach calls h3 a blunder."""
    pytest.importorskip("coach", reason="the coach lives in Pawnder")
    from coach.coach import Coach
    from coach.config import Settings
    from coach.judge import Judge

    judge = Judge(ExampleEngine(), time_s=1.0)
    coach = Coach(Settings.load(), judge, None)
    board = chess.Board(FORK)
    report = coach.judge(board, board.parse_san("h3"))
    assert report.severity == "blunder"
    assert report.refutation.startswith("Nc2+")
    assert "knight_fork" in [m.tag for m in report.motifs]


def test_the_judge_turns_mate_lines_into_big_scores():
    pytest.importorskip("coach", reason="the coach lives in Pawnder")
    from coach.judge import MATE_CP, Judge

    class Mates(Engine):
        def analyse(self, board, time_s, lines=1):
            return [Line([next(iter(board.legal_moves))], mate=-2)]

    ev = Judge(Mates()).analyse(chess.Board())
    assert ev.white_cp == -(MATE_CP - 2)
    assert ev.mate_for(chess.BLACK) == 2


def test_engine_check_command(tmp_path, capsys):
    config = tmp_path / "config.yaml"
    config.write_text("engine:\n  kind: python\n  plugin: engines.example_engine:ExampleEngine\n")
    assert main(["engine", "check", "--time", "0.1", "--config", str(config)]) == 0
    assert "It plugs in" in capsys.readouterr().out

    config.write_text("engine:\n  kind: python\n  plugin: engines.my_engine:Missing\n")
    assert main(["engine", "check", "--config", str(config)]) == 1
    assert "no class called Missing" in capsys.readouterr().out


def test_engine_analyse_shows_any_engine_judging_a_game(tmp_path, capsys):
    """The no-camera demo: the configured engine walks a game and flags the move that loses the exchange."""
    config = tmp_path / "config.yaml"
    config.write_text("engine:\n  kind: python\n  plugin: engines.example_engine:ExampleEngine\n")
    assert main(["engine", "analyse", "--time", "0.3", "--config", str(config)]) == 0
    out = capsys.readouterr().out
    assert "Woodpusher" in out
    assert "26 moves" in out
    assert "9... Qc8?" in out  # walks into Nb6, forking queen and rook

    assert main(["engine", "analyse", str(tmp_path / "missing.pgn"), "--config", str(config)]) == 1


def test_the_coach_command_exists_only_where_a_coach_folder_does():
    import importlib.util

    from chessreader.main import COMMANDS

    assert ("coach" in COMMANDS) == (importlib.util.find_spec("coach") is not None)
