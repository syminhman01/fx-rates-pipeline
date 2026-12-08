DROP TABLE IF EXISTS fx_staging;
CREATE TEMP TABLE fx_staging (LIKE fx_rates);

\copy fx_staging(currency, date, rate, inverse_rate, daily_change_pct, movement) FROM '/tmp/fx_merged.csv' WITH (FORMAT csv, HEADER true, NULL '');

INSERT INTO fx_rates
SELECT *
FROM fx_staging
ON CONFLICT (currency, date) DO UPDATE SET
    rate = EXCLUDED.rate,
    inverse_rate = EXCLUDED.inverse_rate,
    daily_change_pct = EXCLUDED.daily_change_pct,
    movement = EXCLUDED.movement;

SELECT COUNT(*) AS rows_in_fx_rates FROM fx_rates;