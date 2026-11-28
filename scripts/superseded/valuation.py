# Dividend value per ADS, a year from now. The 2027 dividend is paid on 2026 profit; 2028 on 2027 profit at the strip;
# then one dividend held flat forever, on a profit I pick (strip 2028, the 2024-25 average, or strip 2027).
# Payout 55% after 2027 (middle of the 40-60% policy). Peso held at today's TRM. Gross of the 20% withholding.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import facts, trm_on, rows
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']; px = F['ec_ads_close_2026_11_27']; fx = trm_on('2026-11-28')
to_ads = lambda cop_tn: cop_tn * 1e12 / sh * ads / fx
ni = {int(r['earnings_year']): float(r['net_income_attrib_prior_year_cop_bn'])/1000 for r in rows('dividends_and_offsets.csv')}
ni26, ni27, ni28 = 18.47, 14.0, 10.1      # 9M actual plus Q3 again; strip fits from earnings_vs_brent.py
mid = (ni[2024] + ni[2025]) / 2
bond = F['bond_2034_ytm']/100
capm, capm_cds = 0.0474 + 0.0708, 0.0474 + 0.0909   # rates_compare.py: UST 7y + Damodaran Colombia ERP, beta 1
d27 = to_ads(0.60 * ni26)                 # top of policy on 2026 profit
d28 = to_ads(0.55 * ni27)
def value_in_a_year(k, term):
    d = to_ads(0.55 * term)
    return d28/(1+k)**0.4 + d/(1+k)**1.4 + (d/k)/(1+k)**1.4
def value_today(k, term, d27=d27):
    return d27/(1+k)**0.4 + value_in_a_year(k, term)/(1+k)
def implied(term, d27=d27):
    lo, hi = 0.01, 0.6
    for _ in range(100):
        m = (lo+hi)/2
        lo, hi = (m, hi) if value_today(m, term, d27) > px else (lo, m)
    return m
print(f"2027 dividend at 60% of COP {ni26} tn: ${d27:.2f} per ADS; 2028 at 55% of COP {ni27} tn: ${d28:.2f}")
print(f"mid-cycle profit, 2024-25 average: COP {mid:.2f} tn")
for lab, term in (('strip 2028, COP 10.1 tn', ni28), (f'2024-25 average, COP {mid:.1f} tn', mid), ('strip 2027, COP 14.0 tn', ni27)):
    print(f"flat after 2028 on {lab}: dividend ${to_ads(0.55*term):.2f}, price-implied return {implied(term):.1%}")
    for k in (bond+0.03, capm, capm_cds):
        t = value_in_a_year(k, term)
        print(f"    at {k:.2%}: 12-month target ${t:.2f}, plus ${d27:.2f} dividend = {(t+d27)/px-1:+.1%}")
print("price-implied return if the Nation nets COP 15 tn of FEPC (2027 dividend at 92%):",
      f"{implied(mid, to_ads(15/F['nation_stake'])):.1%}")

# the same model on Seeking Alpha consensus EPS instead of my fit: 2028 dividend on 2027 EPS, flat after on 2028 EPS
c = {r['year']: float(r['eps_usd_per_ads']) for r in rows('consensus_eps.csv')}
cd28, cd = 0.55*c['2027'], 0.55*c['2028']
for k in (bond+0.03, capm, capm_cds):
    t = cd28/(1+k)**0.4 + cd/(1+k)**1.4 + (cd/k)/(1+k)**1.4
    print(f"consensus EPS case at {k:.2%}: 12-month target ${t:.2f}, plus ${d27:.2f} = {(t+d27)/px-1:+.1%}")

# The target I publish: the mid-cycle case at 10.98%, less the DIAN claim at a 35% chance of losing (state_ledger.py).
dian_per_ads = 13.4e12 / sh * ads / fx
t = value_in_a_year(bond + 0.03, mid) - 0.35 * dian_per_ads
print(f"published target: ${value_in_a_year(bond+0.03, mid):.2f} less 35% x ${dian_per_ads:.2f} DIAN = ${t:.2f}; with the ${d27:.2f} dividend that's {(t+d27)/px-1:+.1%}")
