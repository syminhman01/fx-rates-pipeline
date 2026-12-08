# Decisions — FX Rates Pipeline (Project 1)

## Source: Frankfurter, not Open-Meteo (09/11/2026)
- Project 1 is FX rates, Frankfurter API (ECB reference rates, free, no key),
  because the project should be finance–banking related.
- Open-Meteo was the 31/10 lock, superseded 09/11. Books is reference only.
- Verified live 09/11: Frankfurter returns 7 business days for
  2026-10-12..2026-10-20, base USD, EUR/GBP/JPY.
  exchangerate.host was 401 (needs key), Stooq was JS-blocked — neither is used.
- Frankfurter has NO VND. Never claim VND.

## Key and columns
- Natural key: `(currency, date)`.
- Columns: `currency,date,rate,inverse_rate,daily_change_pct,movement`.
- `inverse_rate = round(1 / rate, 6)`.
- `daily_change_pct` vs the previous business day of the same currency;
  blank on the first day, `movement = 'first'`.

## Windows
- v0 (Week 1): 2026-10-12..2026-10-20, 7 business days x 3 = 21 rows.
- v1 (Week 2): 2026-10-05..2026-10-22, 14 business days x 3 = 42 rows.
  Merge by key — a naive append would double-count 12–20/10.
  Note: 12/10 EUR change in the merged file is +0.2230% vs 09/10,
  different from v0 where 12/10 was the first day. That is correct.

## Structure refactor (Week 2 Session C)
- v0 was intentionally flat at the repo root so the checker and the
  load SQL worked with relative paths as verified (6/6).
- Refactor at the start of Week 2 Session C:
  `src/fetch_fx.py`, `sql/load.sql` + `sql/analysis.sql` + `sql/schema.sql`,
  `data/fx_tidy.csv` + `data/fx_merged.csv`, `tests/check_fx_merged.py`,
  `docs/decisions.md`. `sql/models/` (dim_currency, fact_fx_daily,
  dim_date), `docker/`, and pytest in `tests/` come in Dec 2026.
- Rule: always run from the repo root, so `data/...` and `sql/...`
  relative paths resolve. `python src/fetch_fx.py`,
  `python tests/check_fx_merged.py`, psql `\i sql/load.sql`.
- Rebuilt 05–08/12/2026 from scratch, understand-first: fetch uses
  pandas + requests, tidy by transpose → melt → sort → per-currency shift.

## Idempotence
- Load uses staging + `INSERT ... ON CONFLICT (currency, date) DO UPDATE`.
  Week 1 used `DO NOTHING`, but Week 2 must use `DO UPDATE` because
  EUR 12/10 change differs from v0 (see Windows above).
- Re-running the fetch and re-running the load must not change the
  row count (21 in v0, 42 in v1).