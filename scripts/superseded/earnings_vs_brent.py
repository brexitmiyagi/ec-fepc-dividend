# Annual profit against Brent in pesos, 2021-2026, and what the CME strip implies for 2027 and 2028.
# Rough on purpose: six points, one driver. Refining margins and the peso move it around a lot.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import facts, rows, trm_avg, trm_on
F = facts()
brent = {r['year']: float(r['brent']) for r in rows('eia_brent_annual.csv')}
ni = {'2021': 15649, '2022': 31605, '2023': 21061, '2024': 13841, '2025': 10488}  # COP bn, SEC XBRL / 2025 20-F
q = {r['quarter']: r for r in rows('ecopetrol_2026_quarters.csv')}
ni['2026'] = float(q['9M26']['net_income_attrib_cop_bn']) + float(q['3Q26']['net_income_attrib_cop_bn'])
m26 = [float(r['brent_avg']) for r in rows('eia_brent_monthly.csv') if r['month'].startswith('2026')]
brent['2026'] = sum(m26) / len(m26)   # Jan-Nov 2026, EIA
xs, ys = [], []
for y in sorted(ni):
    fx = trm_avg(f'{y}-01-01', f'{y}-12-31')
    bc = brent[y] * fx / 1000   # thousand COP a barrel
    xs.append(bc); ys.append(ni[y] / 1000)
    print(f"{y}: Brent ${brent[y]:6.2f} x TRM {fx:7.1f} = COP {bc:5.0f}k/bbl -> profit COP {ni[y]/1000:5.2f} tn")
n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
b = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs); a = my - b*mx
r2 = 1 - sum((y-(a+b*x))**2 for x, y in zip(xs, ys)) / sum((y-my)**2 for y in ys)
print(f"fit: profit (COP tn) = {a:.2f} + {b:.4f} x Brent in thousand COP/bbl, r2 {r2:.2f}")
fx_now = trm_on('2026-11-28')
for y, k in (('2027', 'brent_strip_2027'), ('2028', 'brent_strip_2028')):
    bc = F[k] * fx_now / 1000
    print(f"{y} at the strip ${F[k]} and TRM {fx_now:,.0f}: COP {bc:.0f}k/bbl -> profit about COP {a+b*bc:.1f} tn")
print("residuals (actual minus fit, COP tn):")
for y, x, v in zip(sorted(ni), xs, ys):
    print(f"  {y}: {v - (a + b*x):+.2f}")
