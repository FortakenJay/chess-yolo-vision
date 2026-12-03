"""Config loading for the chess reader."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, field_validator

PROJECT_DIR = Path(__file__).resolve().parent.parent  # the repo root; relative config paths resolve here
DEFAULT_CONFIG = PROJECT_DIR / "config.yaml"


def resolve_path(path: str | Path) -> Path:
    """Resolve a config path against the project root."""
    p = Path(path)
    return p if p.is_absolute() else PROJECT_DIR / p


class CameraSettings(BaseModel):
    host: str = "192.168.4.1"
    http_port: int = 80
    stream_port: int = 81
    source: Literal["capture", "stream"] = "capture"
    framesize: str = "SVGA"
    quality: int = Field(10, ge=4, le=63)
    vflip: bool = False
    hmirror: bool = False
    extra_controls: dict[str, int] = Field(default_factory=dict)
    apply_controls: bool = True
    connect_timeout_s: float = Field(3.0, gt=0)
    read_timeout_s: float = Field(5.0, gt=0)
    reconnect_backoff_s: float = Field(1.0, gt=0)
    reconnect_backoff_max_s: float = Field(10.0, gt=0)

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.http_port}"

    @property
    def stream_url(self) -> str:
        return f"http://{self.host}:{self.stream_port}/stream"

    @property
    def capture_url(self) -> str:
        return f"{self.base_url}/capture"


class CalibrationSettings(BaseModel):
    dir: str = "calib"
    warp_size: int = Field(800, ge=400, le=1600)
    detect_attempts: int = Field(5, ge=1)
    max_reprojection_px: float = Field(4.0, gt=0)
    canny_low: int = 50
    canny_high: int = 150

    @field_validator("warp_size")
    @classmethod
    def divisible_by_8(cls, value: int) -> int:
        if value % 8 != 0:
            raise ValueError("warp_size must be divisible by 8")
        return value


class ViewSettings(BaseModel):
    show_labels: bool = True
    captures_dir: str = "captures"


class RecordSettings(BaseModel):
    dir: str = "recordings"
    fps: float = Field(10.0, gt=0)


class LoggingSettings(BaseModel):
    dir: str = "logs"
    level: str = "INFO"


class GateSettings(BaseModel):
    pixel_threshold: float = 18.0  # gray-level change that counts as motion
    motion_fraction: float = 0.004  # share of board pixels that must change to count as motion
    stable_time_s: float = 0.8  # board must be still this long ...
    min_stable_frames: int = 2  # ... and for at least this many frames


class ReaderSettings(BaseModel):
    scale: float = Field(0.5, gt=0.1, le=1.0)  # work resolution for change maps
    t_low: float = 10.0  # color distance below which a pixel is unchanged
    t_high: float = 28.0  # color distance above which a pixel surely changed
    texture_weight: float = 5.0  # weight of local-contrast change (black pieces on dark squares)
    q_in: float = 0.55  # chance a pixel inside a moved piece's outline visibly changes
    q_out: float = 0.03  # noise rate elsewhere
    q_in_low: float = 0.25  # same, where piece and background share a tone (black on dark)
    off_board_weight: float = (
        1.0  # change beyond the board edge (tall pieces' tops, also hands); capped by on-board evidence
    )
    height_scale: float = 1.0  # scales the assumed piece heights
    min_change_px: float = 900.0  # less observed change than this = nothing happened
    occlusion_fraction: float = 0.35  # more than this share of the board changed = hand/arm in view
    unexplained_alarm_px: float = 6000.0  # change no move explains: ignore below this, ask above


class ConfirmTiers(BaseModel):
    min_score: float = 500.0
    t1_margin: float = 1500.0
    t2_margin: float = 800.0
    max_unexplained: float = 0.35
    max_off_board: float = 3000.0
    wait_off_board: float = 1000.0
    min_end_ratio: float = 0.75
    clear_end_q: float = 0.45
    vote_frames: int = 3


class AiSettings(BaseModel):
    """Which AI to use (tier 3 here; a coach such as Pawnder uses it too). The key lives in .env, never here."""

    provider: str = "auto"  # auto = whichever key is in .env; or gemini, groq, openrouter, openai, anthropic, ...
    model: str = ""  # empty = the provider's default (ai/providers.py)
    review_model: str = ""  # post-game review; empty = the provider's default
    base_url: str = ""  # only for provider: custom
    timeout_s: float = Field(20.0, gt=0)
    check_unsure_moves: bool = False  # tier 3: show before/after photos to the AI when the camera is unsure


class HealthSettings(BaseModel):
    sync_every_moves: int = 10
    sync_min_confidence: float = 0.9
    drift_every_s: float = 10.0
    drift_threshold: float = 0.45
    track_min_px: float = 2.0  # follow camera shifts larger than this (board-corner pixels)


class EngineSettings(BaseModel):
    enabled: bool = True
    kind: Literal["stockfish", "uci", "python"] = "stockfish"  # which engine judges: see engines/
    path: str = ""  # stockfish/uci: the program. Empty = find Stockfish
    plugin: str = "engines.my_engine:MyEngine"  # python: module:Class
    options: dict[str, str | int | bool] = Field(default_factory=dict)  # extra UCI options
    think_time_s: float = 0.5
    multipv: int = 3
    show_best_moves: bool = True  # false = training/review mode: hide best moves while playing


class OpeningsSettings(BaseModel):
    enabled: bool = True
    book: str = ""  # opening book TSV (eco, name, pgn); empty = the bundled one
    show_book_moves: int = 3  # theory moves shown from the current position (0 = name only)


class StorageSettings(BaseModel):
    exports_dir: str = "exports"
    sessions_dir: str = "sessions"
    record_frames: bool = True  # keep every frame for replay testing
    white: str = "White"  # player names in the PGN; `play --white` / `--black` and the P key change them
    black: str = "Black"
    event: str = "Casual Game"  # e.g. "Club night"
    board: str = ""  # which board at a club night, e.g. "3"; empty = no Board tag


class PiecesSettings(BaseModel):
    weights: str = "models/pieces.pt"
    conf: float = 0.15
    use_for_promotion: bool = True


class CoachSettings(BaseModel):
    """Where to send each move the camera reads. A coach such as Pawnder listens there.

    The coach's own settings (when it speaks, its memory) sit in the same `coach:` block of
    config.yaml and are read by the coach itself, so this model ignores them.
    """

    url: str = ""  # e.g. http://localhost:8000; empty = moves are not sent anywhere
    player: Literal["", "white", "black", "both"] = ""  # side to coach; empty = picked on the coach's page


class LeakSettings(BaseModel):
    """Optional links to LEAK, the training site. With no username there are no links."""

    url: str = "https://chess.jihbinluo.com"
    username: str = ""  # your Chess.com username on LEAK


class Settings(BaseModel):
    camera: CameraSettings = Field(default_factory=CameraSettings)
    calibration: CalibrationSettings = Field(default_factory=CalibrationSettings)
    gate: GateSettings = Field(default_factory=GateSettings)
    reader: ReaderSettings = Field(default_factory=ReaderSettings)
    confirm: ConfirmTiers = Field(default_factory=ConfirmTiers)
    ai: AiSettings = Field(default_factory=AiSettings)
    health: HealthSettings = Field(default_factory=HealthSettings)
    engine: EngineSettings = Field(default_factory=EngineSettings)
    openings: OpeningsSettings = Field(default_factory=OpeningsSettings)
    storage: StorageSettings = Field(default_factory=StorageSettings)
    pieces: PiecesSettings = Field(default_factory=PiecesSettings)
    view: ViewSettings = Field(default_factory=ViewSettings)
    record: RecordSettings = Field(default_factory=RecordSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    coach: CoachSettings = Field(default_factory=CoachSettings)
    leak: LeakSettings = Field(default_factory=LeakSettings)


def load_settings(config_path: str | Path = DEFAULT_CONFIG) -> Settings:
    """Load and validate settings from a YAML file."""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return Settings(**data)
