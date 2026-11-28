# The same view without the oil bet: short EC against Petrobras (PBR) or against Brent (BNO).
# Weekly log returns over two years (Seeking Alpha closes, last close of each week, unadjusted).
# Hedge ratio = beta of EC on the hedge; what's left is the Colombia-specific part I'm arguing about.
# Carry: a short pays EC's dividend; the PBR leg receives Petrobras's. BNO pays nothing.
import os, csv, math

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'ec_pbr_bno_ilf_weekly_2024_2026.csv'))))
px = {k: [float(r[f'{k}_close']) for r in rows] for k in ('ec', 'pbr', 'bno', 'ilf')}
ret = {k: [math.log(v[i]/v[i-1]) for i in range(1, len(v))] for k, v in px.items()}

def ols(y, x):
    n = len(y); mx, my = sum(x)/n, sum(y)/n
    sxx = sum((a - mx)**2 for a in x); sxy = sum((a - mx)*(b - my) for a, b in zip(x, y))
    b = sxy/sxx; res = [b2 - my - b*(a - mx) for a, b2 in zip(x, y)]
    syy = sum((b2 - my)**2 for b2 in y)
    return b, sxy/math.sqrt(sxx*syy), math.sqrt(sum(e*e for e in res)/(n - 2))*math.sqrt(52)

EC_YIELD_MARCH = 1.27/13.48           # budgeted March dividend on today's price
PBR_YIELD_FWD = 0.0969                # Seeking Alpha forward dividend yield, read 28 Nov 2026
L = []
ec_vol = math.sqrt(sum((r - sum(ret['ec'])/len(ret['ec']))**2 for r in ret['ec'])/(len(ret['ec']) - 1))*math.sqrt(52)
L.append(f"{len(ret['ec'])} weeks, {rows[0]['week_end']} to {rows[-1]['week_end']}; EC annualised volatility {ec_vol:.0%}")
for k, lab, carry in (('pbr', 'Petrobras', PBR_YIELD_FWD), ('bno', 'Brent fund', 0.0)):
    for span, lab2 in ((len(ret['ec']), 'two years'), (26, 'six months')):
        b, rho, rv = ols(ret['ec'][-span:], ret[k][-span:])
        L.append(f"short $1 EC, long ${b:.2f} {lab} ({lab2}): correlation {rho:.2f}, volatility of what's left {rv:.0%} a year")
    b, rho, rv = ols(ret['ec'], ret[k])
    L.append(f"  dividend carry on the two-year hedge: pay {EC_YIELD_MARCH:.1%} on EC, receive {b*carry:.1%} on {lab}: net {b*carry - EC_YIELD_MARCH:+.1%} a year")
spread = [a - b for a, b in zip(ret['ec'], ret['pbr'])]
m = sum(spread)/len(spread)
sv = math.sqrt(sum((s - m)**2 for s in spread)/(len(spread) - 1))*math.sqrt(52)
L.append(f"dollar for dollar against Petrobras: volatility {sv:.0%} a year, dividend carry {PBR_YIELD_FWD - EC_YIELD_MARCH:+.1%}")
txt = '\n'.join(L)
print(txt)
open(os.path.join(HERE, '..', 'results', 'pair_trade.txt'), 'w').write(txt + '\n')
