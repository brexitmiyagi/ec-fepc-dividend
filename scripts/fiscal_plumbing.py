# Colombia's fuel subsidy runs through Ecopetrol's balance sheet before it reaches the budget.
# Under the modified cash basis the FEPC is accrued outside the central government (GNC);
# the GNC records only payments (MFMP 2024, footnote 90). Since the 2025 budget law the
# Treasury can pay in TES, "not a budgetary operation", or net it against Ecopetrol's dividend.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = {}
for r in csv.DictReader(open(os.path.join(HERE, '..', 'data', 'fiscal_plumbing.csv'))):
    D[(r['item'], int(r['year']))] = float(r['value'])
gdp = {y: D[('gdp_nominal', y)] for y in (2023, 2024, 2025, 2026)}
print("FEPC owed to Ecopetrol at year-end, % of GDP:")
print("  2022: 1.7% (MFMP 2024's own figure for the balance paid in 2023)")
for y in (2023, 2024, 2025, 2026):
    v = D[('fepc_receivable_ye', y)]
    print(f"  {y}: COP {v} tn = {v/gdp[y]:.2%} of {y} GDP" + ("  (MFMP: 1.2%)" if y == 2023 else "") + ("  (estimate)" if y == 2026 else ""))
print("Settled without a cash transfer through the budget:")
for y, k in ((2023, 'dividend_offset'), (2024, 'dividend_offset'), (2026, 'dividend_offset'), (2026, 'tes_payment')):
    v = D[(k, y)]; print(f"  {y} {k}: COP {v} tn = {v/gdp[y]:.2%} of GDP")
d27 = D[('fepc_deficit_2026_due_2027', 2027)]; div27 = D[('ecopetrol_dividend_budget', 2027)]
print(f"2027: fiscal council expects COP {d27} tn of 2026 FEPC deficit due (0.4% of GDP) and can't see it in the plan;")
print(f"      the plan budgets COP {div27} tn of Ecopetrol dividends. Netting one against the other leaves {d27-div27:+.1f} tn.")
print(f"      MFMP 2027 deficit 4.5% of GDP; with the FEPC payment added, about {4.5+0.4:.1f}%; the fiscal council's own number is 5.1%.")
print(f"2026 year-end FEPC (COP 13.1 tn) vs the GNC deficit the MFMP shows for 2026 (5.3% of GDP = COP {0.053*gdp[2026]:.0f} tn): {13.1/(0.053*gdp[2026]):.0%} of it")
acc26 = 1.181 + 4.818 + 4.084 + 3.24   # reported Q1-Q3 2026 accruals (Ecopetrol) + Q4 from fepc_index.py
print(f"2026 FEPC accrual: reported Q1-Q3 {1.181+4.818+4.084:.2f} + Q4 index 3.24 = COP {acc26:.1f} tn = {acc26/gdp[2026]:.2%} of GDP;")
print(f"      the fiscal council's June estimate was COP 9 tn (0.4%). The 2027 bill is about {acc26-9:.1f} tn ({(acc26-9)/gdp[2026]:.2%} of GDP) bigger.")
print(f"      Netting the budgeted dividend ({div27} tn) still leaves COP {acc26-div27:.1f} tn ({(acc26-div27)/gdp[2026]:.2%} of GDP) to pay in cash or TES.")
