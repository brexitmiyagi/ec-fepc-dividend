# The March 2027 dividend, on 2026 profit, under the routes the Treasury has.
from common import facts, trm_on, rows
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']; px = F['ec_ads_close_2026_11_27']
fx = trm_on('2026-11-28') * (1.1293/1.0474)**0.45;  # peso forward for a May 2027 payment
wht = F['dividend_withholding_nonresident']; nat = F['nation_stake']
q = {r['quarter']: r for r in rows('ecopetrol_2026_quarters.csv')}
ni9 = float(q['9M26']['net_income_attrib_cop_bn'])*1e9
q3 = float(q['3Q26']['net_income_attrib_cop_bn'])*1e9; q2 = float(q['2Q26']['net_income_attrib_cop_bn'])*1e9
for lab, q4 in (('Q4 = Q3 again', q3), ('Q4 = Q2 again', q2)):
    print(f"2026 profit if {lab}: COP {(ni9+q4)/1e12:.2f} tn")
ni = ni9 + q3   # base: Q4 no better than Q3, though October Brent averaged ~$124 on EIA
def line(label, total):
    dps = total / sh; usd = dps * ads / fx
    print(f"  {label:<46} payout {total/ni:5.0%}  COP {dps:4.0f}/sh  ${usd:4.2f}/ADS  yield {usd/px:5.1%} gross, {usd*(1-wht)/px:5.1%} after 20% withholding  | Ecopetrol cash out if Nation nets: COP {total*(1-nat)/1e12:.2f} tn")
print(f"base 2026 profit COP {ni/1e12:.2f} tn; ADS ${px}; TRM {fx:,.2f}")
line('2026-style payout (55%, no offset)', 0.551*ni)
line('top of the 40-60% policy', 0.60*ni)
line('2023-style payout (73% of local profit)', 0.73*ni)
for owed in (12.7, 15.0, 18.2):
    line(f'Nation nets a FEPC of COP {owed} tn in full', owed*1e12/nat)
