# The valuation as the note now states it.
# 1. Primary method: sum of the parts on peer EV/EBITDA (as sotp_ev.py), with segment EBITDA taken from
#    the Brent case, so I can solve for the Brent the price needs on this method.
# 2. One profit number everywhere: the integrated three statements (build_model_xlsx.py, '3 statements')
#    come in below the segment build because they carry interest and other taxes explicitly. I take the
#    gap (COP tn) off the segment profit in every year and every case. 2031 on keeps the 2030 gap.
# 3. Cost of equity at 10%, 11.9% and 14%.
# 4. Correction, 28 Nov: the parts now add back what the fuel fund owes Ecopetrol at the end of 2026.
#    Net debt is subtracted, so the receivable has to be added or the parts are short of an asset a
#    buyer would pay for. My index puts it at COP 13.1 (spot) to 14.2 (lagged) trillion after the
#    15 December TES payment. It is collected during 2027 in cash, TES or a dividend offset, so I
#    take it at face less a year at the 12.25% policy rate. The 2027 accrual is not added: that one
#    is still in 2027 EBITDA and won't be collected until 2028.
import os, io, contextlib, runpy, copy
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HERE, 'model2.py'))
G = g['ddm'].__globals__
PX, cme, S0, SH, ADS = G['PX'], G['cme'], G['S0'], G['SH'], G['ADS']
GAP = {'2027': 1.85, '2028': 1.47, '2029': 1.01, '2030': 0.66}   # segment minus integrated profit, '3 statements' sheet
DIAN = 0.65 * 1.0   # $/ADS, probability-weighted, as in sotp_ev.py
RECEIVABLE_YE26 = {'spot': 13.1, 'lagged': 14.2}   # COP tn, my fund index (fepc_index.py)
POLICY_RATE = 0.1225
REC_PV = {k: v/(1 + POLICY_RATE) for k, v in RECEIVABLE_YE26.items()}
REC = sum(REC_PV.values())/2      # central case, midpoint of the two index versions
per = lambda tn, fx=S0: tn*1e12/SH*ADS/fx
def project_int(shift):
    Pj = copy.deepcopy(G['project'](brent_shift=shift))
    for yr in Pj:
        Pj[yr]['ni'] -= GAP.get(yr, 0.66)
    return Pj
def divs(Pj):
    return G['dividends'](Pj, payout27=G['PAYOUT27'])   # March 2027 stays the Treasury's COP 231 a share
def ev_sotp(shift, rec=None):
    rec = REC if rec is None else rec
    p = G['project'](brent_shift=shift)['2027']
    oil_mult, pipe_mult = (2.43 + 2.35)/2, 4.32
    isa_net_debt = 1.538547 + 33.366724 - 3.666526
    ev_ex = (p['ep'] + p['rf'])*oil_mult + p['tr']*pipe_mult
    net_debt_ex = 101.3 - isa_net_debt
    other_nci = (24.586 + 3.8) - (11.191797 + (1 - 0.514)*17.222058)
    return per(ev_ex - net_debt_ex - other_nci + 28.58*0.514 + rec) - DIAN
D0 = divs(project_int(0))
base = ev_sotp(0)
old = ev_sotp(0, rec=0.0)
print(f"fund receivable at end-2026, at face less a year at {POLICY_RATE:.2%}: COP {REC_PV['spot']:.1f} to {REC_PV['lagged']:.1f} tn, central {REC:.1f} tn = ${per(REC):.2f} an ADS")
print(f"primary (EV/EBITDA parts, strip): ${base:.2f} a year out (range ${ev_sotp(0, REC_PV['spot']):.2f} to ${ev_sotp(0, REC_PV['lagged']):.2f}); with the March dividend ${D0[2027]:.2f}: {(base + D0[2027])/PX - 1:+.1%}")
print(f"  before the correction (no receivable): ${old:.2f}, {(old + D0[2027])/PX - 1:+.1%}")
def solve(hurdle):
    lo, hi = -30.0, 120.0
    for _ in range(60):
        m = (lo + hi)/2
        r = (ev_sotp(m) + divs(project_int(m))[2027])/PX - 1
        lo, hi = (lo, m) if r > hurdle else (m, hi)
    return m
print("Brent the price needs on the primary method (whole strip shifted):")
for k in (0.10, 0.119, 0.14):
    for lab, h in (('earn the cost of equity', k), ('reach the SELL line', k - 0.05)):
        s = solve(h)
        print(f"  cost of equity {k:.1%}, {lab} ({h:.1%}): 2027 ${cme['2027'][0]+s:.0f}, 2028 ${cme['2028'][0]+s:.0f}")
print("cross-check, dividend model on integrated profit, options odds 40/27/34:")
odds = {-15.0: 0.396, 0.0: 0.266, 15.0: 0.338}
for k in (0.10, 0.119, 0.14):
    w = sum(p*G['ddm'](divs(project_int(s)), k) for s, p in odds.items()) - 0.35*G['dian']
    print(f"  at {k:.1%}: ${w:.2f}")
print("rating at each cost of equity (primary method, SELL below cost of equity less 5 points):")
r0 = (base + D0[2027])/PX - 1
for k in (0.10, 0.119, 0.14):
    print(f"  {k:.1%}: return {r0:+.1%} vs SELL line {k-0.05:.1%} -> {'SELL' if r0 < k-0.05 else ('BUY' if r0 > k+0.05 else 'HOLD')}")
P = project_int(0)
print("dividend path at the strip, integrated profit (year paid; COP a share; $ an ADS at the peso forward):")
for y, d in D0.items():
    if y > 2031: break
    src = 'Treasury budget' if y == 2027 else f"55% of {y-1} profit {P[str(y-1)]['ni']:.1f} tn"
    cop = d/ADS*SH/SH  # $ per ADS -> COP per share needs the year's peso
    fx = P[str(y)]['fx'] if str(y) in P else None
    print(f"  {y}: ${d:.2f}/ADS" + (f" = COP {d/ADS*fx*G['fwd'](0.45+(y-2027))/G['fwd'](0.59+(y-2027)):.0f}/share" if fx else "") + f"  ({src})")
print(f"yield on ${PX}: March 2027 {D0[2027]/PX:.1%}, 2028 {D0[2028]/PX:.1%}, 2029 {D0[2029]/PX:.1%}")
