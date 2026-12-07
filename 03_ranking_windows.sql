-- 03_ranking_windows.sql

-- (a) Focus List: top 2 SKUs per category by total units sold in last year's festive weeks 37-40.
--     ROW_NUMBER is computed in the CTE and filtered in the outer query
--     (a window result cannot be filtered in the same query's WHERE).
--     Expected sku_ids: 20, 6 | 17, 13 | 10, 11 | 19, 1
WITH festive_totals AS (
    SELECT s.sku_id, s.sku_name, s.category,
           SUM(ws.units_sold) AS festive_units
    FROM weekly_sales ws
    JOIN skus s ON ws.sku_id = s.sku_id
    WHERE ws.week_no BETWEEN 37 AND 40
    GROUP BY s.sku_id, s.sku_name, s.category
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY festive_units DESC) AS rank_in_category
    FROM festive_totals
)
SELECT category, rank_in_category, sku_id, sku_name, festive_units
FROM ranked
WHERE rank_in_category <= 2
ORDER BY category, rank_in_category;

-- (b) Running total: Sweets & Mithai network units per week, weeks 33-40 (ends at 49937)
WITH weekly AS (
    SELECT ws.week_no, SUM(ws.units_sold) AS units
    FROM weekly_sales ws
    JOIN skus s ON ws.sku_id = s.sku_id
    WHERE s.category = 'Sweets & Mithai'
      AND ws.week_no BETWEEN 33 AND 40
    GROUP BY ws.week_no
)
SELECT week_no, units,
       SUM(units) OVER (ORDER BY week_no) AS running_units
FROM weekly
ORDER BY week_no;
