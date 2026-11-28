# The valuation on one page: the sum of the parts behind the $10.70 base value, my 2026-27 estimates
# against consensus, the rating bands and the prices they imply, and what today's price says about the
# odds that Ecopetrol keeps its premium multiple.
# Parts, 2027 at the CME strip: upstream + refining EBITDA x 2.4 (Petrobras/YPF), pipelines x 4.32 (TGS),
# ISA at Ecopetrol's 51.4% of its market value, net debt excluding ISA's, other minorities, the fund
# receivable at face less a year at the policy rate, and 35% of DIAN's claim.
import os, io, csv, contextlib, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    v = runpy.run_path(os.path.join(HERE, 'scenarios.py'))
G, value, D27, PX, REC, DIAN = v['G'], v['value'], v['D27'], v['PX'], v['REC'], v['DIAN']
SH, ADS, S0 = G['SH'], G['ADS'], G['S0']
per = lambda tn: tn*1e12/SH*ADS/S0
p = G['project'](brent_shift=0)['2027']
M_OIL, M_PIPE = 2.4, 4.32
rows = [
    ("Upstream EBITDA 2027", p['ep'], f"x {M_OIL}", p['ep']*M_OIL),
    ("Refining EBITDA 2027", p['rf'], f"x {M_OIL}", p['rf']*M_OIL),
    ("Pipelines EBITDA 2027", p['tr'], f"x {M_PIPE}", p['tr']*M_PIPE),
    ("ISA, 51.4% at market", None, "market", v['ISA_STAKE']),
    ("Net debt excluding ISA's", None, "30 Sep 2026", -v['ND_EX']),
    ("Other minorities", None, "book", -v['OTHER_NCI']),
    ("Fund receivable, PV", None, "12.25%", REC),
]
L = [f"2027 assumptions: Brent ${p['b']:.1f} (CME strip), peso {p['fx']:,.0f}, production {p['prod']:.0f} kboed",
     "", "part                         EBITDA (COP tn)   multiple      value (COP tn)   $ per ADS"]
tot = 0.0
for name, e, m, val in rows:
    tot += val
    L.append(f"{name:<28} {'' if e is None else f'{e:6.1f}':>8}          {m:<12} {val:7.1f}          {per(val):6.2f}")
L.append(f"{'DIAN claim, 35% probability':<28} {'':>8}          {'':<12} {'':>7}          {-DIAN:6.2f}")
base = per(tot) - DIAN
L.append(f"{'Equity value':<28} {'':>8}          {'':<12} {tot:7.1f}          {base:6.2f}")
assert abs(base - value(2.4)) < 0.01, (base, value(2.4))
L.append(f"shares {SH/1e9:.2f} bn, 20 per ADS, converted at today's peso {S0:,.0f}; March 2027 dividend ${D27:.2f} an ADS")

# estimates against consensus
cons = {r['item']: r for r in csv.DictReader(open(os.path.join(HERE, '..', 'data', 'consensus_seeking_alpha_2026_11_27.csv')))}
L.append('')
L.append("estimates vs consensus (Seeking Alpha mean, 27 Nov 2026)")
L.append(f"  EBITDA 2027: mine COP {p['ebitda']:.1f} tn = ${p['ebitda']*1e12/p['fx']/1e9:.1f} bn at my 2027 peso; consensus ${float(cons['ebitda']['fy2027']):.1f} bn")
for line in open(os.path.join(HERE, '..', 'results', 'consensus_check.txt')):
    L.append('  EPS ' + line.strip())

# rating bands
COE = 0.119
sell, buy = COE - 0.05, COE + 0.05
pw = 0.0
oil = {-15.0: 0.396, 0.0: 0.266, 15.0: 0.338}
E = {m: sum(po*value(m, s) for s, po in oil.items()) for m in (2.4, 3.0)}
pw = 0.65*E[2.4] + 0.35*E[3.0]
L.append('')
L.append(f"rating bands at an {COE:.1%} cost of equity: SELL below {sell:.1%} expected 12-month return, HOLD {sell:.1%} to {buy:.1%}, BUY above {buy:.1%}")
L.append(f"12-month price target = probability-weighted value ${pw:.2f}; expected return with the March dividend {(pw + D27)/PX - 1:+.1%} -> SELL")
L.append(f"price at which it becomes a HOLD: ${(pw + D27)/(1 + sell):.2f}; a BUY: ${(pw + D27)/(1 + buy):.2f}")

# what the price implies about the multiple
L.append('')
L.append(f"oil-weighted value: at 2.4x ${E[2.4]:.2f}, at 3.0x ${E[3.0]:.2f}")
for h, lab in ((0.0, 'a zero return'), (sell, 'the SELL line'), (COE, 'the cost of equity')):
    q = (PX*(1 + h) - D27 - E[2.4])/(E[3.0] - E[2.4])
    L.append(f"  odds of the 3.0x premium the price needs to deliver {lab} ({h:.1%}): {q:.0%}")
L.append("my odds: 35%")
txt = '\n'.join(L); print(txt)
open(os.path.join(HERE, '..', 'results', 'sotp_table.txt'), 'w').write(txt + '\n')
