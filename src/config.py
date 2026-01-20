from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class Asset:
    symbol: str
    name: str


@dataclass(frozen=True)
class Paths:
    raw_dir: Path
    processed_dir: Path


@dataclass(frozen=True)
class FeatureConfig:
    return_lags: list[int]
    ma_windows: list[int]
    vol_windows: list[int]
    rsi_window: int


@dataclass(frozen=True)
class ProcessingConfig:
    drop_missing_ohlc: bool
    enforce_business_days: bool


@dataclass(frozen=True)
class AppConfig:
    assets: list[Asset]
    stooq_base_url: str
    paths: Paths
    features: FeatureConfig
    processing: ProcessingConfig


def load_config(config_path: str | Path) -> AppConfig:
    config_path = Path(config_path)
    with config_path.open("r", encoding="utf-8") as f:
        raw: dict[str, Any] = yaml.safe_load(f)

    assets = [Asset(**a) for a in raw["assets"]]
    paths = Paths(
        raw_dir=Path(raw["paths"]["raw_dir"]),
        processed_dir=Path(raw["paths"]["processed_dir"]),
    )
    features = FeatureConfig(**raw["features"])
    processing = ProcessingConfig(**raw["processing"])

    return AppConfig(
        assets=assets,
        stooq_base_url=raw["stooq_base_url"],
        paths=paths,
        features=features,
        processing=processing,
    )
