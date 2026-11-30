"""Checker for Week 2 Session C (FX) — reads data/fx_merged.csv only.
Refactored from session-c-project-fx-checker.py at the start of
Week 2 Session C. Same 6 checks, only the file path changed:
  old: FILE = Path(__file__).with_name("fx_merged.csv")
  new: FILE = ROOT / "data" / "fx_merged.csv"

Run from repo root: python tests/check_fx_merged.py
Pass 6/6 when: header exact, 42 rows (3 currencies x 14 business days
2026-10-05..2026-10-22), no duplicate (currency, date), inverse_rate
== round(1/rate, 6), daily_change_pct + movement match previous row
in the same currency (first row: blank + 'first').
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "fx_merged.csv"
EXPECTED_HEADER = ["currency", "date", "rate", "inverse_rate",
                   "daily_change_pct", "movement"]
EXPECTED_DATES = ["2026-10-05", "2026-10-06", "2026-10-07", "2026-10-08",
                  "2026-10-09", "2026-10-12", "2026-10-13", "2026-10-14",
                  "2026-10-15", "2026-10-16", "2026-10-19", "2026-10-20",
                  "2026-10-21", "2026-10-22"]


def main():
    ok = 0
    if not FILE.exists():
        print(f"FAIL: {FILE.relative_to(ROOT)} not found"); return 1
    with open(FILE, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        f.seek(0); header = next(csv.reader(f))
    if header == EXPECTED_HEADER:
        print("1/6 header OK"); ok += 1
    else:
        print(f"FAIL: header {header}")
    if len(rows) == 42 and {r["currency"] for r in rows} == {"EUR", "GBP", "JPY"}:
        print("2/6 42 rows, 3 currencies OK"); ok += 1
    else:
        print(f"FAIL: {len(rows)} rows")
    if all([r["date"] for r in rows if r["currency"] == c] == EXPECTED_DATES
           for c in ["EUR", "GBP", "JPY"]):
        print("3/6 dates OK (14 business days)"); ok += 1
    else:
        print("FAIL: dates per currency do not match the 14 business days")
    if len({(r["currency"], r["date"]) for r in rows}) == 42:
        print("4/6 no duplicate (currency, date) OK"); ok += 1
    else:
        print("FAIL: duplicate key")
    inv_ok = all(abs(float(r["inverse_rate"]) - round(1 / float(r["rate"]), 6)) <= 1e-6
                 for r in rows)
    print("5/6 inverse_rate OK" if inv_ok else "FAIL: inverse_rate"); ok += inv_ok
    ch_ok = True
    for cur in ["EUR", "GBP", "JPY"]:
        cr = [r for r in rows if r["currency"] == cur]
        for i, r in enumerate(cr):
            if i == 0:
                if r["daily_change_pct"] != "" or r["movement"] != "first":
                    ch_ok = False
            else:
                exp = round((float(r["rate"]) - float(cr[i-1]["rate"])) / float(cr[i-1]["rate"]) * 100, 4)
                exp_mv = "up" if exp > 0 else "down" if exp < 0 else "flat"
                if abs(float(r["daily_change_pct"]) - exp) > 0.0001 or r["movement"] != exp_mv:
                    ch_ok = False
    print("6/6 daily_change_pct + movement OK" if ch_ok else "FAIL: change/movement"); ok += ch_ok
    print(f"\n{ok}/6 — {'PASS' if ok == 6 else 'fix the FAIL lines above'}")
    return 0 if ok == 6 else 1


if __name__ == "__main__":
    sys.exit(main())
