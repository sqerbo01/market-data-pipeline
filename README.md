# QRT Market Data Pipeline (No-token)

End-to-end mini data pipeline:
- Download free historical OHLCV data from Stooq (no API key)
- Clean and validate time series
- Compute trading-oriented features (returns, vol, moving averages, RSI)
- Save outputs as Parquet for downstream research/backtesting

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate   # Windows

pip install -r requirements.txt
