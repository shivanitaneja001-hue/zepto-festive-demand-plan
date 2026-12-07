-- 06_index.sql — effect of an index on sku_id

-- Plan BEFORE the index:
--   QUERY PLAN
--   `--SCAN weekly_sales
--   (full table scan: all 1760 rows are read to find the 88 rows for sku_id 13)
EXPLAIN QUERY PLAN SELECT * FROM weekly_sales WHERE sku_id = 13;

DROP INDEX IF EXISTS idx_ws_sku;   -- lets the script be re-run
CREATE INDEX idx_ws_sku ON weekly_sales(sku_id);

-- Plan AFTER the index:
--   QUERY PLAN
--   `--SEARCH weekly_sales USING INDEX idx_ws_sku (sku_id=?)
--   (index search: SQLite jumps straight to the sku_id 13 rows)
EXPLAIN QUERY PLAN SELECT * FROM weekly_sales WHERE sku_id = 13;

-- Why sku_id suits an index: almost every analysis query filters or joins weekly_sales on
-- sku_id, and each value matches only 88 of 1760 rows (1/20 of the table), so the index lets
-- SQLite read that small slice instead of scanning every row.
