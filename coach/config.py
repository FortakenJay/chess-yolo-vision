"""The coach's settings, read from the same config.yaml as the camera. Secrets stay in .env."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from chessreader.settings import DEFAULT_CONFIG, AiSettings, EngineSettings, load_settings, resolve_path


@dataclass(frozen=True)
class Settings:
    engine: EngineSettings  # which engine judges (config.yaml: engine)
    ai: AiSettings  # which AI words the comments (config.yaml: ai; the key is in .env)
    engine_time_s: float
    player: str  # side being coached at startup: white, black or both
    mistake_cp: int
    threat_cp: int
    db_path: Path

    @classmethod
    def load(cls, config_path: str | Path = DEFAULT_CONFIG) -> Settings:
        cfg = load_settings(config_path)
        return cls(
            engine=cfg.engine,
            ai=cfg.ai,
            engine_time_s=cfg.coach.think_time_s,
            player=cfg.coach.player or "white",
            mistake_cp=cfg.coach.mistake_cp,
            threat_cp=cfg.coach.threat_cp,
            db_path=resolve_path(cfg.coach.db),
        )
