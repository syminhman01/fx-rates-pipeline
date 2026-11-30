"""Project 1 (FX) — Week 2: fetch a wider window, write merged CSV.

Refactored from session-c-fx-starter.py (Week 2) at the start of
Week 2 Session C. Same logic, only paths changed:
  old: run from repo root, writes fx_merged.csv next to the script
  new: run from repo root as `python src/fetch_fx.py`,
       writes data/fx_merged.csv

Source: Frankfurter API (ECB reference rates), free, no key.
  https://api.frankfurter.dev/v1/
Window: 2026-10-05 .. 2026-10-22 (calendar)
  => 14 business days only (no Sat/Sun rates), 3 currencies x 14 = 42 rows
  key (currency, date). This file is a fresh fetch of the whole window,
  NOT an append of Week 1 (21) + new (21) = 42 by append would double-count
  the overlapping 2026-10-12..2026-10-20 week if done naively — merge by key.

Output: data/fx_merged.csv, same columns as Week 1 data/fx_tidy.csv:
  currency,date,rate,inverse_rate,daily_change_pct,movement
daily_change_pct is vs the previous business day IN THIS FILE.

Run: python src/fetch_fx.py
Then: python tests/check_fx_merged.py
"""
import csv
import json
import urllib.request
from pathlib import Path

BASE = "USD"
CURRENCIES = ["EUR", "GBP", "JPY"]
START = "2026-10-05"
END = "2026-10-22"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "fx_merged.csv"


def fetch(start, end):
    url = (f"https://api.frankfurter.dev/v1/{start}..{end}"
           f"?base={BASE}&symbols={','.join(CURRENCIES)}")
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.load(resp)


def tidy(data):
    rates = data["rates"]
    rows = []
    prev = {}
    for date in sorted(rates):
        for cur in sorted(rates[date]):
            rate = rates[date][cur]
            inv = round(1 / rate, 6)
            if cur in prev:
                ch = round((rate - prev[cur]) / prev[cur] * 100, 4)
                mv = "up" if ch > 0 else "down" if ch < 0 else "flat"
                ch_s = f"{ch:.4f}"
            else:
                ch_s = ""
                mv = "first"
            rows.append([cur, date, rate, inv, ch_s, mv])
            prev[cur] = rate
    rows.sort(key=lambda r: (r[0], r[1]))
    return rows


def main():
    rows = tidy(fetch(START, END))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["currency", "date", "rate", "inverse_rate",
                    "daily_change_pct", "movement"])
        w.writerows(rows)
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(rows)} rows")


if __name__ == "__main__":
    main()
