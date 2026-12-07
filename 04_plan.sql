-- 04_plan.sql — baseline, festive uplift and plan table
-- Clean week = stockout_days = 0. Every baseline and uplift uses clean weeks only (except 6(c)).
-- Statements 1 and 2 are exported unedited by export_csvs.py to sku_plan.csv and focus_weeks.csv.

-- (a) Plan table: one row per SKU with sales  ->  sku_plan.csv (20 rows)
WITH pre_festive AS (          -- pre-festive baseline: clean weeks 25-36
    SELECT sku_id, AVG(units_sold) AS pre_avg
    FROM weekly_sales
    WHERE week_no BETWEEN 25 AND 36 AND stockout_days = 0
    GROUP BY sku_id
),
festive AS (                   -- last year's festive weeks: clean weeks 37-40
    SELECT sku_id, AVG(units_sold) AS fest_avg
    FROM weekly_sales
    WHERE week_no BETWEEN 37 AND 40 AND stockout_days = 0
    GROUP BY sku_id
),
sku_uplift AS (                -- SKU-level uplift (inner joins drop SKUs missing either side)
    SELECT s.sku_id, s.category, f.fest_avg / p.pre_avg AS uplift
    FROM skus s
    JOIN pre_festive p ON s.sku_id = p.sku_id
    JOIN festive     f ON s.sku_id = f.sku_id
),
category_uplift AS (           -- plain average of SKU-level uplifts in each category
    SELECT category, AVG(uplift) AS cat_uplift
    FROM sku_uplift
    GROUP BY category
),
current_baseline AS (          -- current baseline: clean weeks 77-88
    SELECT sku_id,
           COUNT(*)        AS clean_weeks,
           AVG(units_sold) AS baseline_avg
    FROM weekly_sales
    WHERE week_no BETWEEN 77 AND 88 AND stockout_days = 0
    GROUP BY sku_id
)
SELECT s.sku_id,
       s.sku_name,
       s.category,
       cb.clean_weeks,
       ROUND(cb.baseline_avg, 2)                AS baseline_units,
       ROUND(cu.cat_uplift, 4)                  AS category_uplift,
       ROUND(cb.baseline_avg * cu.cat_uplift, 0) AS planned_weekly_units,
       co.committed_weekly_units
FROM skus s
JOIN current_baseline cb ON s.sku_id = cb.sku_id
JOIN category_uplift  cu ON s.category = cu.category
JOIN committed_orders co ON s.sku_id = co.sku_id
ORDER BY s.sku_id;

-- (b) Clean rows of the 8 Focus-List SKUs, weeks 77-88  ->  focus_weeks.csv (92 rows)
WITH festive_totals AS (
    SELECT s.sku_id, s.category, SUM(ws.units_sold) AS festive_units
    FROM weekly_sales ws
    JOIN skus s ON ws.sku_id = s.sku_id
    WHERE ws.week_no BETWEEN 37 AND 40
    GROUP BY s.sku_id, s.category
),
focus_list AS (
    SELECT sku_id
    FROM (SELECT sku_id,
                 ROW_NUMBER() OVER (PARTITION BY category ORDER BY festive_units DESC) AS rn
          FROM festive_totals)
    WHERE rn <= 2
)
SELECT ws.week_no, ws.sku_id, s.sku_name, s.category, ws.units_sold
FROM weekly_sales ws
JOIN skus s       ON ws.sku_id = s.sku_id
JOIN focus_list f ON ws.sku_id = f.sku_id
WHERE ws.week_no BETWEEN 77 AND 88
  AND ws.stockout_days = 0
ORDER BY ws.sku_id, ws.week_no;

-- (c) Category uplift WITHOUT the clean-week filter (every row counts)
WITH pre_all AS (
    SELECT sku_id, AVG(units_sold) AS pre_avg
    FROM weekly_sales WHERE week_no BETWEEN 25 AND 36 GROUP BY sku_id
),
fest_all AS (
    SELECT sku_id, AVG(units_sold) AS fest_avg
    FROM weekly_sales WHERE week_no BETWEEN 37 AND 40 GROUP BY sku_id
)
SELECT s.category,
       ROUND(AVG(f.fest_avg / p.pre_avg), 4) AS category_uplift_all_weeks
FROM skus s
JOIN pre_all  p ON s.sku_id = p.sku_id
JOIN fest_all f ON s.sku_id = f.sku_id
GROUP BY s.category
ORDER BY s.category;

-- Comparison (clean-week vs all-weeks category_uplift):
--   Dry Fruits & Gifting  2.0771 vs 2.0073
--   Pooja & Decor         3.0651 vs 2.8552
--   Snacks & Beverages    1.4270 vs 1.3723
--   Sweets & Mithai       2.4028 vs 2.2939
-- Every all-weeks uplift is lower. In a stock-out week a SKU sells for only part of the week,
-- so the recorded units understate demand. Stock-outs are far more common in festive weeks
-- (22.5% of SKU-weeks) than in regular weeks (6.01%), so counting every row pulls down the
-- festive average (the numerator) much more than the pre-festive average (the denominator).
-- The ratio therefore shrinks. Planning on the all-weeks uplift would under-order exactly
-- the festive SKUs that sell out, which is why the plan uses clean weeks only.
