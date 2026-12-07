# Decision Memo: Festive Commitments, Weeks 89–92

*To: Category leads · Data: simulated, weeks 1–88 · Sources: sku_plan.csv, focus_weeks.csv, zepto_stocking_risk.xlsx, python_check_output.txt*

## Headline

Five of eight Focus-List SKUs have under an 80% chance of covering festive weekly demand at committed quantities; full cover needs 2,117 more units a week, led by Ghee 1 L (+777).

## Context

Before week 89 we confirm or top up each weekly commitment. Committed units total 33,170 a week versus 33,656 planned units (−486, −1.4%); plan = clean-week baseline × category uplift. Stock-outs hit 22.5% of festive SKU-weeks versus 6.01% of regular ones, so only clean weeks are used.

## Insight

- Committed vs planned units by category: Sweets & Mithai −490 (−4.8%), Pooja & Decor −326 (−4.4%); Dry Fruits & Gifting +196, Snacks & Beverages +134.
- Cover probability (target ≥ 0.80): Ghee 0.26, Kaju Katli 0.29, Incense Sticks 0.47, Cola 0.66, Diya Set 0.74. Covered: Dates 0.94, Cashew Nuts 0.84, Potato Chips 0.82.
- Hold-back test: baseline vs actual weeks 85–88 differed by −3.37% to +2.12% per category.
- No SKU is marked Review; the largest mean-median gap (Ghee, 52.67 units, 0.43 × sd) does not contradict the bell-curve assumption.

## Recommendation

- **Top up** Ghee +777, Kaju Katli +535, Incense Sticks +429, Cola +249 and Diya Set +127 units/week. Owner: category leads. Due: 10 Dec 2026.
- **Confirm** supplier capacity for top-ups. Owner: procurement lead. Due: 11 Dec 2026.
- **Keep** commitments for Dates, Cashew Nuts and Potato Chips. Owner: category leads. Due: 10 Dec 2026.
- **Track** weekly stock-outs on all eight SKUs. Owner: planning analyst. Due: weekly from 21 Dec 2026.

## Limitations

- The data is simulated. Stock-out weeks are excluded rather than corrected, so true demand in those weeks is unknown, and why stock-outs cluster in festive weeks is cause unknown.
- Uplift comes from one festive season (four weeks). Promotions, competitor activity or a shifted festival date could change it.
- NORM.DIST assumes normal, independent weekly demand. With only 10–12 clean weeks per SKU, the sd estimates are uncertain.
- The plan covers only the 20 SKUs with history. The Millet Ladoo Gift Box has no sales and no confirmed lead time.
