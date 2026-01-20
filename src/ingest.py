from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import requests


@dataclass(frozen=True)
class DownloadResult:
    symbol: str
    csv_path: Path


def stooq_daily_csv_url(base_url: str, symbol: str) -> str:
    # Stooq endpoint:
    # https://stooq.com/q/d/l/?s=aapl.us&i=d
    return f"{base_url}?s={symbol}&i=d"


def download_csv(url: str, out_path: Path, timeout_s: int = 30) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)

    resp = requests.get(url, timeout=timeout_s)
    resp.raise_for_status()

    # Stooq returns text/csv
    out_path.write_bytes(resp.content)


def ingest_asset(base_url: str, symbol: str, raw_dir: Path) -> DownloadResult:
    url = stooq_daily_csv_url(base_url, symbol)
    out_path = raw_dir / f"{symbol}.csv"
    download_csv(url, out_path)
    return DownloadResult(symbol=symbol, csv_path=out_path)
