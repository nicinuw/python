#!/usr/bin/env python3
"""Investment thesis tracker: pulls current price, analyst price-target
estimates, company announcements, and news headlines for a stock, and
optionally logs a snapshot so you can watch your thesis play out over time.

Usage:
    python3 thesis_tracker.py [TICKER] [--news-count N] [--log] [--log-file PATH]

Examples:
    python3 thesis_tracker.py                 # report on TSLA
    python3 thesis_tracker.py NVDA --log       # report on NVDA, append a snapshot
"""

import argparse
import csv
import os
import sys
from datetime import datetime, timezone

import yfinance as yf

DEFAULT_TICKER = "TSLA"
DEFAULT_LOG_FILE = "thesis_log.csv"
LOG_FIELDS = [
    "timestamp", "ticker", "price", "day_low", "day_high",
    "fifty_two_week_low", "fifty_two_week_high",
    "target_low", "target_mean", "target_high",
    "num_analysts", "recommendation",
]


def fetch_quote(info):
    return {
        "price": info.get("currentPrice") or info.get("regularMarketPrice"),
        "day_low": info.get("dayLow"),
        "day_high": info.get("dayHigh"),
        "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
        "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
        "volume": info.get("volume"),
        "avg_volume": info.get("averageVolume"),
        "market_cap": info.get("marketCap"),
    }


def fetch_estimates(info):
    return {
        "target_low": info.get("targetLowPrice"),
        "target_mean": info.get("targetMeanPrice"),
        "target_high": info.get("targetHighPrice"),
        "num_analysts": info.get("numberOfAnalystOpinions"),
        "recommendation": info.get("recommendationKey"),
    }


def _article_fields(article):
    content = article.get("content", article)
    title = content.get("title")
    provider = content.get("provider") or {}
    publisher = provider.get("displayName") or content.get("publisher")
    url = (content.get("canonicalUrl") or {}).get("url") or content.get("link")
    pub_date = content.get("pubDate") or content.get("providerPublishTime")
    return title, publisher, url, pub_date


def fetch_items(ticker_obj, tab, count):
    try:
        raw = ticker_obj.get_news(count=count, tab=tab)
    except Exception as exc:
        return [], str(exc)
    items = []
    for article in raw[:count]:
        title, publisher, url, pub_date = _article_fields(article)
        if title:
            items.append({"title": title, "publisher": publisher, "url": url, "date": pub_date})
    return items, None


def format_money(value):
    if value is None:
        return "n/a"
    if value >= 1e9:
        return f"${value / 1e9:.2f}B"
    return f"${value:,.2f}"


def print_report(ticker, quote, estimates, news, press_releases, errors):
    print(f"\n=== Thesis Tracker: {ticker} ===")
    print(f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n")

    print("-- Price --")
    print(f"  Current price:      {format_money(quote['price'])}")
    print(f"  Day range:           {format_money(quote['day_low'])} - {format_money(quote['day_high'])}")
    print(f"  52-week range:       {format_money(quote['fifty_two_week_low'])} - {format_money(quote['fifty_two_week_high'])}")
    print(f"  Volume / avg:        {quote['volume'] or 'n/a'} / {quote['avg_volume'] or 'n/a'}")
    print(f"  Market cap:          {format_money(quote['market_cap'])}")

    print("\n-- Analyst Estimates --")
    print(f"  Target low/mean/high: {format_money(estimates['target_low'])} / "
          f"{format_money(estimates['target_mean'])} / {format_money(estimates['target_high'])}")
    print(f"  # Analysts:          {estimates['num_analysts'] or 'n/a'}")
    print(f"  Consensus:           {estimates['recommendation'] or 'n/a'}")

    print("\n-- Company Announcements / Press Releases --")
    if errors.get("press releases"):
        print(f"  [unavailable: {errors['press releases']}]")
    elif not press_releases:
        print("  No recent press releases found.")
    else:
        for item in press_releases:
            print(f"  - {item['title']}  ({item['publisher'] or 'n/a'})")
            if item["url"]:
                print(f"      {item['url']}")

    print("\n-- Latest News --")
    if errors.get("news"):
        print(f"  [unavailable: {errors['news']}]")
    elif not news:
        print("  No recent news found.")
    else:
        for item in news:
            print(f"  - {item['title']}  ({item['publisher'] or 'n/a'})")
            if item["url"]:
                print(f"      {item['url']}")
    print()


def log_snapshot(log_file, ticker, quote, estimates):
    row = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "ticker": ticker,
        "price": quote["price"],
        "day_low": quote["day_low"],
        "day_high": quote["day_high"],
        "fifty_two_week_low": quote["fifty_two_week_low"],
        "fifty_two_week_high": quote["fifty_two_week_high"],
        "target_low": estimates["target_low"],
        "target_mean": estimates["target_mean"],
        "target_high": estimates["target_high"],
        "num_analysts": estimates["num_analysts"],
        "recommendation": estimates["recommendation"],
    }
    file_exists = os.path.isfile(log_file)
    with open(log_file, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)
    print(f"Snapshot appended to {log_file}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticker", nargs="?", default=DEFAULT_TICKER, help="Stock ticker (default: TSLA)")
    parser.add_argument("--news-count", type=int, default=8, help="Number of news/press-release items to show")
    parser.add_argument("--log", action="store_true", help="Append a price/estimate snapshot to a CSV log")
    parser.add_argument("--log-file", default=DEFAULT_LOG_FILE, help=f"CSV log path (default: {DEFAULT_LOG_FILE})")
    args = parser.parse_args()

    ticker = args.ticker.upper()
    t = yf.Ticker(ticker)

    try:
        info = t.get_info()
    except Exception as exc:
        print(f"Failed to fetch data for {ticker}: {exc}", file=sys.stderr)
        sys.exit(1)

    quote = fetch_quote(info)
    estimates = fetch_estimates(info)

    errors = {}
    news, news_err = fetch_items(t, "news", args.news_count)
    if news_err:
        errors["news"] = news_err
    press_releases, pr_err = fetch_items(t, "press releases", args.news_count)
    if pr_err:
        errors["press releases"] = pr_err

    print_report(ticker, quote, estimates, news, press_releases, errors)

    if args.log:
        log_snapshot(args.log_file, ticker, quote, estimates)


if __name__ == "__main__":
    main()
