-- Project 1 (FX) — 3 analysis queries, Week 2 (42 rows).
-- Refactored from session-c-queries-fx.sql at the start of
-- Week 2 Session C. Same queries, only the file moved to sql/.
-- Run in database project1, after loading data/fx_merged.csv
-- with sql/load.sql (run psql from the repo root).
-- Expected (verified 2026-11-09 from the Frankfurter API):
--   Q1 avg rate: EUR 0.8920, GBP 0.7530, JPY 158.1107
--   Q2 min/max:  EUR 0.88739 / 0.89469 ; GBP 0.74617 / 0.75731 ; JPY 157.05 / 158.60
--   Q3 biggest single-day move: EUR 2026-10-07, +0.8226% ;
--     GBP 2026-10-16, -0.6650% ; JPY 2026-10-22, -0.5257%

-- Q1: average rate per currency
SELECT currency, ROUND(AVG(rate), 4) AS avg_rate, COUNT(*) AS days
FROM fx_rates GROUP BY currency ORDER BY currency;

-- Q2: min / max rate and range per currency
SELECT currency, MIN(rate) AS min_rate, MAX(rate) AS max_rate,
       ROUND(MAX(rate) - MIN(rate), 4) AS range_rate
FROM fx_rates GROUP BY currency ORDER BY currency;

-- Q3: biggest single-day move per currency
SELECT DISTINCT ON (currency)
       currency, date, daily_change_pct, movement
FROM fx_rates
WHERE daily_change_pct IS NOT NULL
ORDER BY currency, ABS(daily_change_pct) DESC;
