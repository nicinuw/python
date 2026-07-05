# python

## thesis_tracker.py

Pulls current price, analyst price-target estimates, company announcements,
and news headlines for a stock ticker via Yahoo Finance, and can log
snapshots over time to track an investment thesis.

```
pip install -r requirements.txt
python3 thesis_tracker.py TSLA
python3 thesis_tracker.py TSLA --log        # also append a snapshot to thesis_log.csv
```

Requires outbound network access to Yahoo Finance (`*.finance.yahoo.com`).
