# One number for the dependency on the multiple and on oil: a probability-weighted value.
# Oil: the CME strip shifted -$15, 0, +$15, at odds from CME options (40/27/34, options_implied_odds.py).
# Multiple on upstream and refining: 2.4x (Petrobras/YPF, and Ecopetrol's own 2016-2020 level against
# Petrobras) with 65%; 3.0x (the premium holds) with 35%. That split is my judgement.
# Then the bull case at full strength, in $/ADS: refining at Q3 2026's record margin for all of 2027,
# ISA sold at a 30% control premium, both on top of 3.0x and +$15 oil.
# And the peso: value at a weaker and stronger peso, with net debt held in pesos or all in dollars.
import os, io, contextlib, runpy

HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    v = runpy.run_path(os.path.join(HERE, 'valuation_primary.py'))
G, PX, REC, DIAN = v['G'], v['PX'], v['REC'], v['DIAN']
SH, ADS, S0 = G['SH'], G['ADS'], G['S0']
D27 = v['D0'][2027]
PIPE, ISA_ND = 4.32, 1.538547 + 33.366724 - 3.666526
ND_EX = 101.3 - ISA_ND
OTHER_NCI = (24.586 + 3.8) - (11.191797 + (1 - 0.514)*17.222058)
ISA_STAKE = 28.58*0.514

def per(tn, fx): return tn*1e12/SH*ADS/fx
def value(mult, shift=0.0, fx_mult=1.0, rf=None, isa_prem=0.0, debt_usd=False):
    p = G['project'](brent_shift=shift, fx_mult=fx_mult)['2027']
    rfe = p['rf'] if rf is None else rf
    ev = (p['ep'] + rfe)*mult + p['tr']*PIPE
    nd = ND_EX*(fx_mult if debt_usd else 1.0)
    return per(ev - nd - OTHER_NCI + ISA_STAKE*(1 + isa_prem) + REC, S0*fx_mult) - DIAN

L = []
odds_oil = {-15.0: 0.396, 0.0: 0.266, 15.0: 0.338}
odds_mult = {2.4: 0.65, 3.0: 0.35}
ev_val = 0.0
L.append("scenario                       odds    value $/ADS   return incl. March")
for m, pm in odds_mult.items():
    for s, po in odds_oil.items():
        val = value(m, s); pr = pm*po; ev_val += pr*val
        L.append(f"{m:.1f}x, strip {s:+.0f}               {pr:5.1%}    {val:6.2f}        {(val + D27)/PX - 1:+6.1%}")
L.append(f"probability-weighted value ${ev_val:.2f}, {(ev_val + D27)/PX - 1:+.1%} with the March dividend")

# bull case pieces
cme = G['cme']
c27 = G['fwd_crack']('2027')[0]
m27 = G['a_rf'] + G['b_rf']*c27
p0 = G['project'](brent_shift=0)['2027']
fx27 = p0['fx'] if 'fx' in p0 else S0
cash = G['REF_CASH_COP']*(1 + G['COP_INFL'])
rf_rec = p0['rf']*(45.6*fx27 - cash)/(m27*fx27 - cash)
base = value(2.4)
L.append('')
L.append(f"bull pieces on the 2.4x strip value of ${base:.2f}:")
L.append(f"  refining at Q3 2026's record $45.6/bbl margin all 2027 (my strip margin ${m27:.1f}): EBITDA {p0['rf']:.1f} -> {rf_rec:.1f} tn, +${value(2.4, rf=rf_rec) - base:.2f}")
L.append(f"  ISA sold at a 30% control premium: +${value(2.4, isa_prem=0.30) - base:.2f}")
L.append(f"  multiple 3.0x: +${value(3.0) - base:.2f}; Brent strip +$15: +${value(2.4, 15) - base:.2f}")
bull = value(3.0, 15, rf=None, isa_prem=0.30)
p15 = G['project'](brent_shift=15)['2027']
rf15 = p15['rf']*(45.6*fx27 - cash)/(m27*fx27 - cash)
bull_all = value(3.0, 15, rf=rf15, isa_prem=0.30)
L.append(f"  all together (3.0x, +$15, record refining, ISA sale): ${bull_all:.2f}, {(bull_all + D27)/PX - 1:+.1%}")

# peso
L.append('')
L.append("peso sensitivity (2.4x, strip): peso vs today's forward path, net debt in pesos / net debt in dollars")
for fm in (0.9, 1.0, 1.1, 1.2):
    a, b = value(2.4, fx_mult=fm), value(2.4, fx_mult=fm, debt_usd=True)
    L.append(f"  peso x{fm:.1f} (COP {S0*fm:,.0f} today): ${a:.2f} / ${b:.2f}")
txt = '\n'.join(L)
print(txt)
open(os.path.join(HERE, '..', 'results', 'scenarios.txt'), 'w').write(txt + '\n')
