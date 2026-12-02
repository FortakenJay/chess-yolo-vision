"""Finding Stockfish when config.yaml was written on another computer."""

from engines import uci


def test_configured_path_wins(tmp_path):
    exe = tmp_path / "stockfish"
    exe.write_text("")
    assert uci.find_stockfish(exe) == str(exe)


def test_windows_path_on_another_computer_falls_back_to_path(tmp_path, monkeypatch):
    exe = tmp_path / "stockfish"
    exe.write_text("")
    monkeypatch.setattr(uci.shutil, "which", lambda name: str(exe) if name == "stockfish" else None)
    assert uci.find_stockfish(r"C:\Users\Jay\stockfish-windows-x86-64-avx2.exe") == str(exe)


def test_none_found(tmp_path, monkeypatch):
    monkeypatch.setattr(uci.shutil, "which", lambda name: None)
    monkeypatch.setattr(uci, "_COMMON_PATHS", (str(tmp_path / "missing"),))
    monkeypatch.setattr(uci, "_LOCAL_DIRS", (tmp_path,))
    assert uci.find_stockfish(r"C:\nowhere\stockfish.exe") is None
