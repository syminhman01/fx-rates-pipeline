# FX Rates Pipeline — Project 1 v1
FX rates data pipeline: Frankfurter API (ECB) -> Python -> PostgreSQL.

## Source decision
Project 1: FX rates, Frankfurter API, base USD, EUR/GBP/JPY,
because of pipeline / time-series / repeatable incremental ingest,
in a finance domain. Open-Meteo was dropped on 09/11/2026.
- Source: Frankfurter API (ECB reference rates), free, no key.
- Base: USD. Currencies: EUR, GBP, JPY. No VND — Frankfurter has none.
- Window v1: 2026-10-05 to 2026-10-22 (calendar).
  FX has no weekend rates, so this gives 14 business days
  (05–09, 12–16, 19–22 Oct) x 3 currencies = 42 rows.
- Natural key: (currency, date).
- Columns: currency,date,rate,inverse_rate,daily_change_pct,movement
- inverse_rate = round(1 / rate, 6)
- daily_change_pct vs the previous business day of the same
  currency; blank on the first day, movement = 'first'.

## Pipeline
1. Ingest: py src/fetch_fx.py -> data/fx_merged.csv (42 rows)
   Fetch uses pandas + requests, tidy by transpose -> melt ->
   sort by (currency, date) -> per-currency shift.
2. Check: py tests/check_fx_merged.py -> 6/6
   Re-running the fetch must not change the file.
3. Load: PostgreSQL database project1, table fx_rates,
   staging + ON CONFLICT (currency, date) DO UPDATE.
   Week 1 used DO NOTHING, but Week 2 must use DO UPDATE
   because EUR 12/10 change differs from v0 (+0.2230% vs blank).
   Re-running the load must not change the row count (42).
   psql runs in Docker container my-postgres; files reach it
   via `docker cp ... my-postgres:/tmp/...`, then `\i /tmp/load.sql`.
4. Analyse: sql/analysis.sql — avg rate, min/max/range,
   biggest single-day move per currency.

## Structure
Refactored at the start of Week 2 Session C (21 -> 42 rows):
.
├── README.md
├── .gitignore
├── src/
│   └── fetch_fx.py
├── sql/
│   ├── schema.sql
│   ├── load.sql
│   ├── analysis.sql
│   └── models/     # dim_currency, fact_fx_daily, dim_date (Dec 2026)
├── data/
│   ├── fx_tidy.csv      # v0, 21 rows
│   └── fx_merged.csv    # v1, 42 rows
├── tests/
│   └── check_fx_merged.py
├── docker/         # docker-compose.yml for PostgreSQL (from Dec)
└── docs/
    └── decisions.md

## Results (v1)
- Rows loaded: 42
- Avg rate: EUR 0.8920, GBP 0.7530, JPY 158.1107
- Min / max: EUR 0.88739 / 0.89469; GBP 0.74617 / 0.75731; JPY 157.05 / 158.60
- Biggest single-day move: EUR 2026-10-07, +0.8226%;
  GBP 2026-10-16, -0.6650%; JPY 2026-10-22, -0.5257%.

## Results (v0)
- Rows loaded: 21
- Avg rate: EUR 0.8921, GBP 0.7526, JPY 158.22
- Biggest single-day move: EUR 2026-10-16, -0.4001%;
  GBP 2026-10-16, -0.6650%; JPY 2026-10-13, -0.3026%.