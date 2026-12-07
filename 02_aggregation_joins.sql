-- 02_aggregation_joins.sql

-- (a) INNER JOIN + GROUP BY + HAVING: category totals above 300,000 units
--     (expected: Snacks & Beverages 589886, Sweets & Mithai 365161)
SELECT s.category,
       SUM(ws.units_sold)    AS total_units,
       SUM(ws.stockout_days) AS total_stockout_days
FROM weekly_sales ws
INNER JOIN skus s ON ws.sku_id = s.sku_id
GROUP BY s.category
HAVING SUM(ws.units_sold) > 300000
ORDER BY total_units DESC;

-- (b) LEFT JOIN: weeks of history per SKU; the new launch (sku_id 21) surfaces first with 0.
--     COUNT(ws.week_no) counts only matched rows; COUNT(*) would wrongly give 1 for sku 21.
SELECT s.sku_id, s.sku_name,
       COUNT(ws.week_no) AS sku_weeks
FROM skus s
LEFT JOIN weekly_sales ws ON s.sku_id = ws.sku_id
GROUP BY s.sku_id, s.sku_name
ORDER BY sku_weeks ASC, s.sku_id;

-- (c) Stock-out incidence by season (two CTEs + JOIN to calendar_weeks)
--     (expected: Festive 18 of 80 = 22.5; Regular 101 of 1680 = 6.01)
WITH sku_weeks AS (
    SELECT c.season, COUNT(*) AS total_sku_weeks
    FROM weekly_sales ws
    JOIN calendar_weeks c ON ws.week_no = c.week_no
    GROUP BY c.season
),
stockout_weeks AS (
    SELECT c.season, COUNT(*) AS affected_sku_weeks
    FROM weekly_sales ws
    JOIN calendar_weeks c ON ws.week_no = c.week_no
    WHERE ws.stockout_days > 0
    GROUP BY c.season
)
SELECT t.season,
       t.total_sku_weeks,
       a.affected_sku_weeks,
       ROUND(a.affected_sku_weeks * 100.0 / t.total_sku_weeks, 2) AS incidence_pct
FROM sku_weeks t
JOIN stockout_weeks a ON t.season = a.season
ORDER BY t.season;
