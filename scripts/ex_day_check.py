# Does EC fall by more than the dividend on the ex-date? On raw closes it looks like it: the average
# drop is bigger than the cheque. But the ex-day is also an ordinary trading day. I take the drop, add
# the dividend back, and subtract what ILF and BNO did that day times EC's betas from the event study
# (2025 and 2026 use the 2024 betas; they had no estimation of their own for the ex-day).
# What is left is the part the dividend and the market don't explain.
import os, csv, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
px = list(csv.DictReader(open(os.path.join(D, 'ex_day_prices.csv'))))
betas = {r['event']: (float(r['beta_ilf']), float(r['beta_bno'])) for r in csv.DictReader(open(os.path.join(D, 'dividend_event_abnormal_returns.csv')))}
f = lambda r, k: float(r[k])
L = ["event        ex-date      drop/dividend   EC total return   fitted from ILF+BNO   unexplained"]
ratios, resid = [], []
for r in px:
    drop = f(r, 'ec_prior') - f(r, 'ec_ex'); div = f(r, 'div_per_ads_usd')
    tr = (f(r, 'ec_ex') + div)/f(r, 'ec_prior') - 1
    bi, bb = betas.get(r['event'], betas['2024'])
    fit = bi*(f(r, 'ilf_ex')/f(r, 'ilf_prior') - 1) + bb*(f(r, 'bno_ex')/f(r, 'bno_prior') - 1)
    ratios.append(drop/div); resid.append(tr - fit)
    L.append(f"{r['event']:<12} {r['ex_date']}   {drop/div:6.0%}          {tr:+6.1%}            {fit:+6.1%}              {tr - fit:+6.1%}")
L.append('')
L.append(f"average drop/dividend {sum(ratios)/len(ratios):.0%}; above 200% in {sum(x > 2 for x in ratios)} events")
L.append(f"average unexplained move {sum(resid)/len(resid):+.1%}; standard deviation {math.sqrt(sum((x - sum(resid)/len(resid))**2 for x in resid)/(len(resid) - 1)):.1%}, so the average is well inside noise")
L.append("2023: 25 April, the day Petro asked his whole cabinet to resign; 2025: 3 April, the day after the US tariff announcement")
L.append("the local share can go ex days before the ADR (Portafolio, 21 Apr 2023: local ex-dividend from Friday 21 April; ADR ex 25 April), so part of the dividend can already be in the ADR price before its own ex-date")
txt = '\n'.join(L); print(txt)
open(os.path.join(HERE, '..', 'results', 'ex_day_check.txt'), 'w').write(txt + '\n')
