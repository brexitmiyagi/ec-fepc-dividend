# Does the rating depend on my choices? Every combination of the four calls I made
# (odds, terminal growth, March payout, peso link), and each valuation half on its own.
import os, io, contextlib, runpy, itertools, csv
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HERE, 'model2.py'))
PX, dian, sotp, CAPM = g['PX'], g['dian'], g['sotp_net'], g['CAPM']
SELL_LINE = 0.119 - 0.05
SHIFT = g['SHIFT']
ODDS = {'options 40/27/34': g['ODDS_OPT'], 'mine 25/50/25': g['ODDS_MINE']}
TERM = {'-2%': -0.02, 'flat': 0.0}
PAY = {'budget 49%': g['PAYOUT27'], '60%': 0.60}
BETA = {'2021-26': g['beta_recent'], '2005-26': g['beta_long']}
rows = []
for (on, o), (tn, t), (pn, p), (bn, b) in itertools.product(ODDS.items(), TERM.items(), PAY.items(), BETA.items()):
    G = g['ddm'].__globals__   # runpy hands back a copy; the functions read the original
    G['TERM_G'] = t; G['beta'] = b
    vals = {}
    for n, sh in SHIFT.items():
        Pj = g['project'](brent_shift=sh); Dj = g['dividends'](Pj, payout27=p)
        vals[n] = g['ddm'](Dj, CAPM)
        if n == 'Base': base_d27 = Dj[2027]
    cash = sum(o[n]*vals[n] for n in SHIFT)
    blend = 0.5*cash + 0.5*sotp - 0.35*dian
    r_blend = (blend + base_d27)/PX - 1
    r_cash = (cash - 0.35*dian + base_d27)/PX - 1
    r_parts = (sotp - 0.35*dian + base_d27)/PX - 1
    rows.append((on, tn, pn, bn, base_d27, cash - 0.35*dian, sotp - 0.35*dian, blend, r_cash, r_parts, r_blend))
print(f"SELL line {SELL_LINE:.1%}. Columns: cash-only, parts-only, half each (target), returns incl. March dividend")
for r in rows:
    flag = 'SELL' if max(r[8], r[9], r[10]) < SELL_LINE else ('SELL' if r[10] < SELL_LINE else 'HOLD')
    print(f"{r[0]:17s} {r[1]:5s} {r[2]:10s} peso {r[3]}: March ${r[4]:.2f} | cash ${r[5]:.2f} ({r[8]:+.0%}) parts ${r[6]:.2f} ({r[9]:+.0%}) target ${r[7]:.2f} ({r[10]:+.0%}) -> {flag}")
t = [r[7] for r in rows]; rc = [r[8] for r in rows]; rp = [r[9] for r in rows]; rb = [r[10] for r in rows]
print(f"targets across all 16: ${min(t):.2f} to ${max(t):.2f}; returns: cash-only {min(rc):+.0%} to {max(rc):+.0%}, parts-only {min(rp):+.0%} to {max(rp):+.0%}, blend {min(rb):+.0%} to {max(rb):+.0%}")
print(f"every row below the SELL line on all three methods: {all(max(r[8], r[9], r[10]) < SELL_LINE for r in rows)}")
with open(os.path.join(HERE, '..', 'results', 'robustness.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['odds', 'terminal', 'march_payout', 'peso_link', 'march_div', 'cash_value', 'parts_value', 'target', 'ret_cash', 'ret_parts', 'ret_target'])
    for r in rows: w.writerow([*r[:4]] + [round(x, 4) for x in r[4:]])
