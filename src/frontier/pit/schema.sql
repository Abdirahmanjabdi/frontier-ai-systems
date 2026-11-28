-- Bitemporal schema.
--   prices:        one row per (ticker, trade_date). Known at end of trade_date.
--   fundamentals:  one row per (ticker, period_end, published_at).
--                  period_end   = the fiscal period the number describes (valid time)
--                  published_at = the date the market could first see it (knowledge time)
--                  A restatement is a second row with the same period_end and a later published_at.
-- Point-in-time rule: a feature for trade_date t may only use rows with published_at <= t.
-- Among those, take the latest period_end, then its latest published version.

CREATE TABLE IF NOT EXISTS prices (
    ticker     TEXT    NOT NULL,
    trade_date INTEGER NOT NULL,  -- day index; integers keep the lesson about time, not date parsing
    close      REAL    NOT NULL CHECK (close > 0),
    PRIMARY KEY (ticker, trade_date)
) WITHOUT ROWID;

-- No primary key on purpose: vendor feeds arrive as an append-only log. The as-of index
-- is created by the loader, so you can measure the query with and without it.
CREATE TABLE IF NOT EXISTS fundamentals (
    id           INTEGER PRIMARY KEY,
    ticker       TEXT    NOT NULL,
    period_end   INTEGER NOT NULL,
    published_at INTEGER NOT NULL,
    earnings     REAL    NOT NULL,
    CHECK (published_at >= period_end)
);
