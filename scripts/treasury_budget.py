# The Treasury's own number for next March's dividend, and how its past numbers did.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'treasury_ecopetrol_budget.csv'))))
SH, NATION, NI26 = 41116694690, 0.8849, 19.23
for r in R:
    b = float(r['budget_june_prior_year_cop_bn'])
    if r['actual_cop_bn']:
        a = float(r['actual_cop_bn']); print(f"{r['year_received']}: budgeted {b:,.0f} bn, received {a:,.0f} bn ({a/b-1:+.0%})")
b27 = float(R[-1]['budget_june_prior_year_cop_bn'])
tot = b27/NATION
print(f"2027 budget {b27:,.0f} bn to the Nation -> {tot:,.0f} bn in total = COP {tot*1e9/SH:.0f} a share = {tot/1e3/NI26:.1%} of my COP {NI26} tn 2026 profit")
print(f"at the past misses (-13% to +21%): COP {tot*1e9/SH*0.87:.0f} to {tot*1e9/SH*1.21:.0f} a share, {tot/1e3/NI26*0.87:.0%} to {tot/1e3/NI26*1.21:.0%} payout")
print(f"payout of 60% matches the budget only if the Treasury expects 2026 profit of COP {tot/1e3/0.6:.1f} tn")
