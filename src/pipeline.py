from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.config import load_config
from src.features import build_features
from src.ingest import ingest_asset
from src.transform import transform_asset


def ensure_dirs(*dirs: Path) -> None:
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)


def run_pipeline(config_path: str | Path) -> None:
    cfg = load_config(config_path)

    raw_dir = cfg.paths.raw_dir
    processed_dir = cfg.paths.processed_dir
    ensure_dirs(raw_dir, processed_dir)

    all_outputs: list[pd.DataFrame] = []

    for asset in cfg.assets:
        print(f"[{datetime.utcnow().isoformat()}] Ingest: {asset.symbol}")
        dl = ingest_asset(cfg.stooq_base_url, asset.symbol, raw_dir)

        print(f"[{datetime.utcnow().isoformat()}] Transform: {asset.symbol}")
        clean_res = transform_asset(
            symbol=asset.symbol,
            csv_path=dl.csv_path,
            drop_missing_ohlc=cfg.processing.drop_missing_ohlc,
            enforce_business_days=cfg.processing.enforce_business_days,
        )

        print(f"[{datetime.utcnow().isoformat()}] Features: {asset.symbol}")
        feat = build_features(
            clean_res.df,
            return_lags=cfg.features.return_lags,
            ma_windows=cfg.features.ma_windows,
            vol_windows=cfg.features.vol_windows,
            rsi_window=cfg.features.rsi_window,
        )

        feat = feat.reset_index().rename(columns={"index": "Date"})
        feat.insert(0, "symbol", asset.symbol)
        feat.insert(1, "name", asset.name)

        out_path = processed_dir / f"{asset.symbol}.parquet"
        feat.to_parquet(out_path, index=False)
        print(f"[{datetime.utcnow().isoformat()}] Saved: {out_path}")

        all_outputs.append(feat)

    combined = pd.concat(all_outputs, ignore_index=True)
    combined_path = processed_dir / "all_assets.parquet"
    combined.to_parquet(combined_path, index=False)
    print(f"[{datetime.utcnow().isoformat()}] Saved: {combined_path}")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=str, required=True)
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_pipeline(args.config)
