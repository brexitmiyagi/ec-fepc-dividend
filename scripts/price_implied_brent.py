# What the price needs. The whole Brent strip shift at which my value earns the 11.9% cost of equity
# (and at which it reaches the 6.9% SELL line), for the blend and for each half on its own.
import os, io, contextlib, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HERE, 'model2.py'))
G = g['ddm'].__globals__
PX, CAPM, dian, cme = g['PX'], g['CAPM'], g['dian'], g['cme']
def values(sh):
    Pj = G['project'](brent_shift=sh); Dj = G['dividends'](Pj, payout27=G['PAYOUT27'])
    cash = G['ddm'](Dj, CAPM) - 0.35*dian
    p27 = Pj['2027']; fx = p27['fx']
    parts = (G['ep_ni'](p27['ep'], p27['s'], 1.0, prod=p27['prod'], fx=fx)*G['pe_oil'] + G['ref_ni'](p27['rf'])*G['pe_oil']
             + 3.921*fx/3455.2*G['pipe_mult'] + G['isa_mkt'] - G['isa_acq_debt'])
    parts = G['per_ads'](parts, G['S0']) - 0.35*dian
    return cash, parts, Dj[2027]
def solve(which, hurdle):
    lo, hi = -10.0, 80.0
    for _ in range(50):
        m = (lo+hi)/2; c, p, d = values(m)
        v = {'blend': 0.5*c + 0.5*p, 'cash': c, 'parts': p}[which]
        lo, hi = (lo, m) if (v + d)/PX - 1 > hurdle else (m, hi)
    return m
for which in ('blend', 'cash', 'parts'):
    for name, h in (('cost of equity 11.9%', 0.119), ('SELL line 6.9%', 0.069)):
        s = solve(which, h)
        print(f"{which:5s}: earns the {name} with the strip {s:+.1f} -> 2027 Brent ${cme['2027'][0]+s:.0f}, 2028 ${cme['2028'][0]+s:.0f}")
