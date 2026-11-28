# What explains Ecopetrol's fall from 13 to 19 November 2026?
# I split the ADR's move into a US-market part (SPY), a Latin America part (ILF),
# an oil part (BNO, the Brent fund) and what is left. Betas are fitted on daily
# log returns from May to 12 November. I drop 23-27 October because ILF's
# prices that week look wrong (an 11% drop that isn't in its holdings).
# Then I check whether the local share fell as much as the ADR, using the weekly
# BVC closes, so I can tell an ADR problem from a Colombia problem.
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
OUT = os.path.join(HERE, '..', 'results')

d = pd.read_csv(os.path.join(DATA, 'ec_factors_daily_2026.csv'), parse_dates=['date']).set_index('date')
cols = ['ec_close', 'spy_close', 'ilf_close', 'bno_close']
r = np.log(d[cols]).diff().dropna()
bad = (r.index >= '2026-10-23') & (r.index <= '2026-10-27')
est = r[(r.index <= '2026-11-12') & ~bad]

def fit(sample, factors):
    X = np.c_[np.ones(len(sample)), sample[factors].values]
    b = np.linalg.lstsq(X, sample['ec_close'].values, rcond=None)[0]
    resid = sample['ec_close'].values - X @ b
    return b, resid.std(ddof=len(factors) + 1)

lines = []
win = r[(r.index >= '2026-11-16') & (r.index <= '2026-11-19')]
tot = win.sum()
lines.append(f"window 13 Nov close to 19 Nov close, {len(win)} trading days")
lines.append(f"EC {tot.ec_close*100:+.1f}%  SPY {tot.spy_close*100:+.1f}%  ILF {tot.ilf_close*100:+.1f}%  BNO {tot.bno_close*100:+.1f}%  (log returns)")

for name, f in [('ILF + oil', ['ilf_close', 'bno_close']),
                ('SPY + ILF + oil', ['spy_close', 'ilf_close', 'bno_close'])]:
    b, sd = fit(est, f)
    parts = {k: b[i + 1] * tot[k] for i, k in enumerate(f)}
    alpha = b[0] * len(win)
    resid = tot.ec_close - sum(parts.values()) - alpha
    z = resid / (sd * np.sqrt(len(win)))
    lines.append('')
    lines.append(f"model: {name}, n={len(est)}, betas " + ', '.join(f"{k.split('_')[0]} {b[i+1]:.2f}" for i, k in enumerate(f)) + f", daily resid sd {sd*100:.2f}%")
    for k, v in parts.items():
        lines.append(f"  {k.split('_')[0]} part {v*100:+.1f} pts")
    lines.append(f"  left over {resid*100:+.1f} pts, z = {z:.2f}")
    if name.startswith('SPY'):
        daily = win['ec_close'] - b[0] - win[f].values @ b[1:]
        for dt, v in daily.items():
            lines.append(f"    {dt.date()} left over {v*100:+.1f} pts")

# down-day betas: do betas rise when markets fall?
down = est[est.spy_close < 0]
b_dn, _ = fit(down, ['spy_close', 'ilf_close', 'bno_close'])
parts = b_dn[1] * tot.spy_close + b_dn[2] * tot.ilf_close + b_dn[3] * tot.bno_close
lines.append('')
lines.append(f"same model fitted on SPY down days only (n={len(down)}): betas SPY {b_dn[1]:.2f}, ILF {b_dn[2]:.2f}, oil {b_dn[3]:.2f}; left over {(tot.ec_close-parts-b_dn[0]*len(win))*100:+.1f} pts")

# ADR versus local: weekly closes, 13 Nov and 20 Nov
w = pd.read_csv(os.path.join(DATA, 'adr_vs_local_weekly.csv'))
a = w[w.adr_date == '2026-11-13'].iloc[0]
c = w[w.adr_date == '2026-11-20'].iloc[0]
fx0 = a.ecopetrol_local_close_cop * 20 / a.ec_adr_close_usd
fx1 = c.ecopetrol_local_close_cop * 20 / c.ec_adr_close_usd
lines.append('')
lines.append(f"week to 20 Nov: ADR {c.ec_adr_close_usd/a.ec_adr_close_usd*100-100:+.1f}%, local share {c.ecopetrol_local_close_cop/a.ecopetrol_local_close_cop*100-100:+.1f}% in pesos, implied peso {fx0/fx1*100-100:+.1f}% vs the dollar (COP {fx0:,.0f} to {fx1:,.0f})")

txt = '\n'.join(lines)
print(txt)
open(os.path.join(OUT, 'november_drop.txt'), 'w').write(txt + '\n')
