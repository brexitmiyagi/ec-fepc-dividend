# What the ADS price needs: the flat dividend, forever, that makes $13.48 fair at a given return,
# and the profit and Brent that dividend takes at a 55% payout, using the fit from earnings_vs_brent.py.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import facts, trm_on, rows
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']; px = F['ec_ads_close_2026_11_27']; fx = trm_on('2026-11-28')
a, b = -19.41, 0.1142      # profit COP tn = a + b * Brent (thousand COP/bbl)
bond = F['bond_2034_ytm']/100
for k in (bond, bond+0.03, bond+0.05):
    d = px*k
    profit = d*fx/ads*sh/0.55/1e12
    brent_cop = (profit - a)/b
    print(f"at {k:.2%}: ${d:.2f}/ADS a year forever -> COP {profit:.1f} tn profit at 55% payout -> Brent COP {brent_cop:.0f}k/bbl = ${brent_cop*1000/fx:.0f} at today's peso")
print("profit history (COP tn) for comparison:")
for r in rows('dividends_and_offsets.csv'):
    print(f"   {r['earnings_year']}: COP {float(r['net_income_attrib_prior_year_cop_bn'])/1000:.1f} tn")
print("   2026: COP 18.5 tn (9M actual plus Q3 again)")
