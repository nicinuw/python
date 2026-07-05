#!/usr/bin/env python3
"""Snapshot price data, fundamentals, and a hand-maintained thesis checklist
for a ticker, appending one JSON record per run to a log file.

Usage:
    python3 thesis_tracker.py TSLA
"""

import argparse
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import yfinance as yf

LOG_DIR = Path(__file__).parent / "logs"
LOG_FILE = LOG_DIR / "thesis_log.jsonl"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("thesis_tracker")

# Investment-thesis checklists per ticker. Edit "status" ("on_track",
# "watch", "at_risk", "broken") and "notes" by hand as your view evolves;
# each run snapshots the current state alongside freshly pulled data.
THESIS_CHECKLIST = {
    "TSLA": [
        {
            "item": "FSD/robotaxi rollout progressing toward wide commercial deployment",
            "status": "watch",
            "notes": "",
        },
        {
            "item": "Automotive gross margin (ex-regulatory credits) stabilizing or improving",
            "status": "watch",
            "notes": "",
        },
        {
            "item": "Energy storage (Megapack) deployment growth remains strong YoY",
            "status": "watch",
            "notes": "",
        },
        {
            "item": "Vehicle delivery growth reaccelerating vs. prior year",
            "status": "watch",
            "notes": "",
        },
        {
            "item": "Balance sheet stays net-cash / free-cash-flow positive",
            "status": "watch",
            "notes": "",
        },
    ],
}

FUNDAMENTAL_KEYS = [
    "trailingPE",
    "forwardPE",
    "grossMargins",
    "operatingMargins",
    "profitMargins",
    "revenueGrowth",
    "earningsGrowth",
    "freeCashflow",
    "totalCash",
    "totalDebt",
    "returnOnEquity",
]


def fetch_market_data(ticker: yf.Ticker) -> dict:
    fi = ticker.fast_info
    last_price = fi.get("lastPrice")
    prev_close = fi.get("previousClose")
    change_pct = None
    if last_price is not None and prev_close:
        change_pct = round((last_price - prev_close) / prev_close * 100, 2)
    return {
        "last_price": last_price,
        "previous_close": prev_close,
        "change_pct": change_pct,
        "day_high": fi.get("dayHigh"),
        "day_low": fi.get("dayLow"),
        "year_high": fi.get("yearHigh"),
        "year_low": fi.get("yearLow"),
        "market_cap": fi.get("marketCap"),
        "fifty_day_average": fi.get("fiftyDayAverage"),
        "two_hundred_day_average": fi.get("twoHundredDayAverage"),
    }


def fetch_fundamentals(ticker: yf.Ticker) -> dict:
    info = ticker.get_info()
    if not info:
        raise ValueError("no fundamentals data returned")
    return {key: info.get(key) for key in FUNDAMENTAL_KEYS}


def build_record(symbol: str) -> dict:
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "ticker": symbol,
        "checklist": THESIS_CHECKLIST.get(symbol, []),
        "market_data": None,
        "fundamentals": None,
        "errors": [],
    }

    ticker = yf.Ticker(symbol)

    try:
        record["market_data"] = fetch_market_data(ticker)
        logger.info("Fetched market data for %s", symbol)
    except Exception as exc:
        msg = f"market data fetch failed: {exc}"
        logger.warning(msg)
        record["errors"].append(msg)

    try:
        record["fundamentals"] = fetch_fundamentals(ticker)
        logger.info("Fetched fundamentals for %s", symbol)
    except Exception as exc:
        msg = f"fundamentals fetch failed: {exc}"
        logger.warning(msg)
        record["errors"].append(msg)

    if not THESIS_CHECKLIST.get(symbol):
        logger.info("No thesis checklist configured for %s; logging market/fundamental data only.", symbol)

    return record


def log_record(record: dict) -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a") as f:
        f.write(json.dumps(record) + "\n")
    logger.info("Logged record to %s", LOG_FILE)


def main():
    parser = argparse.ArgumentParser(
        description="Snapshot price/fundamental data and a thesis checklist for a ticker."
    )
    parser.add_argument("ticker", help="Ticker symbol, e.g. TSLA")
    args = parser.parse_args()

    symbol = args.ticker.upper()
    record = build_record(symbol)
    log_record(record)
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
