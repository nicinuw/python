---
name: tsla-thesis-recap
description: Runs thesis_tracker.py (repo root) and turns its output into a readable market recap for TSLA (or another ticker). Use this whenever the user asks for a "Tesla market recap", "TSLA daily recap", "how's TSLA looking", "check the TSLA thesis", "run the thesis tracker", or generally wants an update on the Tesla investment thesis or its price/fundamentals — even if they don't name the script directly. Also use this for a scheduled/automatic daily recap firing.
---

# TSLA Thesis Recap

Turns a run of `thesis_tracker.py` into a short, readable recap instead of a
JSON dump. The script lives at the repo root (`thesis_tracker.py`) and prints
one JSON record (also appended to `logs/thesis_log.jsonl`).

## Steps

1. **Make sure `yfinance` is importable.** If `python3 -c "import yfinance"`
   fails, run `pip3 install -q yfinance` first.
2. **Run the tracker** from the repo root:
   ```bash
   python3 thesis_tracker.py TSLA
   ```
   Default to `TSLA` unless the user names a different ticker. Note:
   `THESIS_CHECKLIST` in `thesis_tracker.py` currently only has entries for
   TSLA — other tickers will still get price/fundamental data, just no
   checklist section.
3. **Parse the JSON** the script printed to stdout (or, if that's awkward to
   capture, read the last line of `logs/thesis_log.jsonl`).
4. **Write the recap** using the structure below. Never just paste the raw
   JSON at the user — always translate it into prose/bullets.

## Recap format

```
📈 TSLA Market Recap — <date, human readable>

Price: $<last_price> (<+/-change_pct>% vs prior close)
Range today: $<day_low>–$<day_high>  |  52w: $<year_low>–$<year_high>
Market cap: $<market_cap, abbreviated e.g. "1.02T">
50d avg: $<fifty_day_average>  200d avg: $<two_hundred_day_average>

Fundamentals: trailing P/E <trailingPE>, gross margin <grossMargins as %>,
operating margin <operatingMargins as %>, revenue growth <revenueGrowth as %>
(fill in only the fields that came back non-null; omit a fundamentals line
entirely if the whole fundamentals block is null)

Thesis checklist:
- <status emoji> <item> — <notes, or "no notes" if empty>
  (✅ on_track, 👀 watch, ⚠️ at_risk, ❌ broken)

⚠️ Notes: <plain-English version of anything in "errors">
(only include this section if `errors` is non-empty — e.g. explain that live
data couldn't be reached rather than showing a stack trace)
```

Keep it tight — this is a recap, not a report. If `market_data` and
`fundamentals` are both null (e.g. no network access to Yahoo Finance from
this environment), say so plainly in one line and still show the checklist,
since that part doesn't depend on network access.

## Editing the thesis checklist

The checklist items, statuses, and notes are hand-maintained constants in
`THESIS_CHECKLIST` inside `thesis_tracker.py` — they are not derived from any
API. If the user says something like "mark the FSD item as at_risk" or "add a
new checklist item about Cybertruck volume", edit that dict directly, then
mention that the change is only local until committed/pushed if this is a
git-tracked session.
