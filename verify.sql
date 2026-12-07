-- verify.sql — results after running generate_data.py (seed 2026)
-- sqlite_version()            -> 3.53.1 (>= 3.25 needed for window functions)
-- skus                        -> 21
-- calendar_weeks              -> 92
-- weekly_sales                -> 1760
-- committed_orders            -> 20
-- calendar_weeks by season    -> Festive 8 | Regular 84

SELECT sqlite_version();

SELECT COUNT(*) AS n_skus             FROM skus;
SELECT COUNT(*) AS n_calendar_weeks   FROM calendar_weeks;
SELECT COUNT(*) AS n_weekly_sales     FROM weekly_sales;
SELECT COUNT(*) AS n_committed_orders FROM committed_orders;

SELECT season, COUNT(*) AS n_weeks
FROM calendar_weeks
GROUP BY season;
