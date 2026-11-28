# How the Nation has set the dividend against what the Treasury owes Ecopetrol.
# Five decisions with a published FEPC year-end balance (2021-2025 profit).
# Too few points for a real regression with three drivers, so I fit one driver
# (FEPC balance as a share of the year's profit) and print the table.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "..", "data", "reaction_function.csv"))))

x, y, z = [], [], []
print("profit year  payout  FEPC YE  FEPC/profit  offset next yr  GNC balance  Brent")
for r in rows:
    fe = float(r["fepc_ye_cop_tn"]); ni = float(r["ni_local_cop_tn"]); po = float(r["payout_pct_company"])
    off = float(r["offset_next_year_cop_tn"])
    x.append(fe / ni); y.append(po); z.append(off / fe)
    print(f"{r['earnings_year']:>11} {po:6.1f}% {fe:8.1f} {fe/ni:11.2f} {off:15.1f} {r['gnc_balance_earnings_year_pct_gdp'] or 'n/a':>12} {r['brent_avg_earnings_year']:>6}")

def ols(x, y):
    n = len(x); mx = sum(x)/n; my = sum(y)/n
    b = sum((a-mx)*(c-my) for a, c in zip(x, y)) / sum((a-mx)**2 for a in x)
    a = my - b*mx
    ss_res = sum((c-(a+b*v))**2 for v, c in zip(x, y)); ss_tot = sum((c-my)**2 for c in y)
    return a, b, 1-ss_res/ss_tot

a, b, r2 = ols(x, y)
print(f"\npayout % = {a:.1f} + {b:.1f} x (FEPC year-end / profit)   R2 {r2:.2f}, n=5")

# 2026: FEPC year-end from model2's tracker (13.5) on 2026E local profit (19.23)
fe26, ni26 = 13.5, 19.23
print(f"2026E: FEPC/profit {fe26/ni26:.2f} -> fitted payout {a+b*fe26/ni26:.1f}%")
print("Offset share of FEPC balance in the following year:", [f"{v:.0%}" for v in z])
print("Offsets were used only when the balance was above COP 20 tn (2022, 2023).")
