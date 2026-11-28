# Monthly FEPC index

What the fuel fund (FEPC) owes on regulated diesel and gasoline, month by month, rebuilt from public data. I update it each month and keep every miss.

## Method

For each month: (US Gulf Coast spot x the month's average TRM + a delivery cost) minus the producer income the ministries set, times national fossil volumes.

- Gulf Coast spot: EIA ULSD and conventional gasoline (data/eia_products_monthly.csv).
- TRM: Banco de la Republica (data/trm_daily_banrep.csv).
- Producer income: each CREG circular (data/producer_income_official_2026.csv), day-weighted inside the month.
- Volumes: SICOM national sales, H1 2026 (diesel 961.1m gallons, gasoline 1,113.5m), 90% fossil per the CREG price structure.
- Delivery cost: one number, COP 28,000 a barrel (about $8), fitted on Q1-Q3 2026. It stands for freight, insurance, port and losses.

Calibrated to Ecopetrol's reported accrual, so it reads as the Ecopetrol-equivalent bill. If other importers also accrue, the whole fund is larger.

## How to update

1. Add the month's EIA prices and TRM.
2. If CREG published a circular, add a row to producer_income_official_2026.csv.
3. Run `python scripts/fepc_index.py`. It rewrites results/fepc_index_monthly.csv.
4. When Ecopetrol reports a quarter, add it below and in data/quarterly_drivers.csv.

## Record against reported accruals

| Quarter | Reported | Spot index | Miss | Lagged index | Miss |
|---|---|---|---|---|---|
| Q1 2026 | 1.18 | 1.54 | +30% | 1.14 | -4% |
| Q2 2026 | 4.82 | 4.44 | -8% | 4.95 | +3% |
| Q3 2026 | 4.08 | 4.11 | +1% | 4.01 | -2% |
| Q4 2026 | due early March 2027 | 3.24 | | 4.35 | |

The Q1 miss on the spot version is January and February, when gasoline was above parity at same-month prices. Averaging each month's spot with the previous month's (a half-month lag) closes most of it, which points to timing in how the fund prices parity. I couldn't find the ministry's exact window. The lagged version has two fitted choices on three quarters, so Q4 is the first real test of both. Year-end receivable: 13.1 (spot) or 14.2 (lagged).

The live page with the index, the miss log, the adjusted deficit and the scorecard of calls is the Colombia FEPC Monitor.

## Next update

After CREG's December circular (if any) and EIA's December prices, early January 2027.
