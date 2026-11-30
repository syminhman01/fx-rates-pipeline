-- Project 1 (FX) — schema for fx_rates.
-- Extracted from sql/load.sql at the Week 2 Session C refactor.
-- load.sql still contains this same CREATE TABLE (IF NOT EXISTS),
-- so running load.sql alone still works. This file is the
-- single place to read the table definition; in Dec, dim_currency /
-- fact_fx_daily go in sql/models/ and this file stays the raw table.
-- Run from the repo root: \i sql/schema.sql

CREATE TABLE IF NOT EXISTS fx_rates (
    currency         TEXT NOT NULL,
    date             DATE NOT NULL,
    rate             NUMERIC NOT NULL,
    inverse_rate     NUMERIC NOT NULL,
    daily_change_pct NUMERIC,
    movement         TEXT NOT NULL CHECK (movement IN ('first','up','down','flat')),
    PRIMARY KEY (currency, date)
);
