CREATE TABLE IF NOT EXISTS fx_rates (
    currency TEXT NOT NULL,
    date     DATE NOT NULL,
    rate     NUMERIC NOT NULL,
    inverse_rate NUMERIC NOT NULL,
    daily_change_pct NUMERIC,
    movement TEXT NOT NULL CHECK (movement IN('first','up', 'down', 'flat')),
    PRIMARY KEY (currency, date)
);