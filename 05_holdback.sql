-- 05_holdback.sql — hold-back test of the baseline method on weeks whose outcome is known.
-- Baseline = average over each SKU's clean weeks 73-84; actual = average of ALL rows in weeks 85-88.
-- gap_pct = (actual - baseline) * 100.0 / baseline, averaged per category.

WITH holdback_baseline AS (
    SELECT sku_id, AVG(units_sold) AS baseline
    FROM weekly_sales
    WHERE week_no BETWEEN 73 AND 84 AND stockout_days = 0
    GROUP BY sku_id
),
holdback_actual AS (
    SELECT sku_id, AVG(units_sold) AS actual
    FROM weekly_sales
    WHERE week_no BETWEEN 85 AND 88
    GROUP BY sku_id
)
SELECT s.category,
       COUNT(*) AS n_skus,
       ROUND(AVG((a.actual - b.baseline) * 100.0 / b.baseline), 2) AS avg_gap_pct
FROM skus s
JOIN holdback_baseline b ON s.sku_id = b.sku_id
JOIN holdback_actual   a ON s.sku_id = a.sku_id
GROUP BY s.category
ORDER BY s.category;
-- Result: Dry Fruits & Gifting 5 SKUs -3.37 | Pooja & Decor 6 SKUs -2.77 |
--         Snacks & Beverages 4 SKUs -1.15 | Sweets & Mithai 5 SKUs 2.12
-- Every category's average gap is within +/-3.4%, so the clean-week baseline predicted the
-- following four weeks closely. (The actuals include stock-out weeks, which pull them slightly down.)
