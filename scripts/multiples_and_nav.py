# Is the SELL just a choice of cheap peers? Three checks.
# 1. The oil multiple the price implies: hold pipelines at the TGS multiple, ISA at market, the fund
#    receivable and net debt as in valuation_primary.py, and solve for the EV/EBITDA on upstream and
#    refining that makes the value equal today's price.
# 2. The value and rating at oil multiples from 2.4x (Petrobras/YPF) to 4.0x, with the European
#    integrated median (Shell, TotalEnergies, BP, Eni, Equinor) in between. Forward EV/EBITDA from
#    Seeking Alpha, read 28 Nov 2026.
# 3. A reserves value that doesn't use peers at all: the SEC standardized measure of Ecopetrol's
#    proved reserves at end-2025 (COP 107.0 tn at $68.64 Brent, 10% discount), repriced to 2026's
#    average Brent and the CME strip, at the peso forward. Proved reserves only, no Brava (bought
#    in 2026), so it's a floor for upstream.
import os, io, csv, contextlib, runpy, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
with contextlib.redirect_stdout(io.StringIO()):
    v = runpy.run_path(os.path.join(HERE, 'valuation_primary.py'))
G, per, PX, REC, DIAN = v['G'], v['per'], v['PX'], v['REC'], v['DIAN']
D27 = v['D0'][2027]
p27 = G['project'](brent_shift=0)['2027']
PIPE = 4.32
ISA_ND = 1.538547 + 33.366724 - 3.666526
ND_EX = 101.3 - ISA_ND
OTHER_NCI = (24.586 + 3.8) - (11.191797 + (1 - 0.514)*17.222058)
ISA_STAKE = 28.58*0.514

def value(oil_mult, upstream_override=None):
    up = p27['ep']*oil_mult if upstream_override is None else upstream_override
    ev = up + p27['rf']*oil_mult + p27['tr']*PIPE
    return per(ev - ND_EX - OTHER_NCI + ISA_STAKE + REC) - DIAN

peers = {r['ticker']: float(r['ev_ebitda_fy1']) for r in csv.DictReader(open(os.path.join(DATA, 'peer_multiples_2026_11_28.csv')))}
euro = statistics.median([peers[t] for t in ('SHEL', 'TTE', 'BP', 'E', 'EQNR')])
latam = (peers['PBR'] + peers['YPF'])/2

L = []
L.append(f"2027 EBITDA (COP tn): upstream {p27['ep']:.1f}, refining {p27['rf']:.1f}, pipelines {p27['tr']:.1f}")
L.append(f"forward EV/EBITDA: Petrobras {peers['PBR']}, YPF {peers['YPF']} (average {latam:.2f}); European median {euro:.2f} (Shell {peers['SHEL']}, Total {peers['TTE']}, BP {peers['BP']}, Eni {peers['E']}, Equinor {peers['EQNR']})")

# 1. implied multiple: value today = price (no dividend added, the price is what's paid today)
lo, hi = 0.5, 10.0
for _ in range(60):
    m = (lo + hi)/2
    lo, hi = (m, hi) if value(m) < PX else (lo, m)
L.append(f"oil multiple the price implies (value = ${PX}): {m:.2f}x, against {latam:.2f}x for Petrobras/YPF and {euro:.2f}x for the European median")
lo, hi = 0.5, 10.0
for _ in range(60):
    mm = (lo + hi)/2
    r = (value(mm) + D27)/PX - 1
    lo, hi = (mm, hi) if r < 0.069 else (lo, mm)
L.append(f"oil multiple that gets to my SELL line (6.9% with the March dividend): {mm:.2f}x")

# 2. sensitivity
L.append('')
L.append("oil multiple   value $/ADS   return incl. March   rating at 10% / 11.9% / 14%")
for lab, mlt in [('2.4x', 2.4), ('3.0x', 3.0), ('3.5x', 3.5), (f'{euro:.2f}x Europe', euro), ('4.0x', 4.0)]:
    val = value(mlt); r = (val + D27)/PX - 1
    rat = ['SELL' if r < k - 0.05 else ('BUY' if r > k + 0.05 else 'HOLD') for k in (0.10, 0.119, 0.14)]
    L.append(f"{lab:<14} {val:>8.2f}      {r:+7.1%}            {' / '.join(rat)}")

# 3. reserves value, year by year in dollars.
# Per barrel from the end-2025 SEC disclosure: future inflows, production and development costs
# divided by proved reserves. Revenue per barrel moves with Brent; costs per barrel held in dollars.
# Reserves roll to end-2026 by taking off 2026 output and adding back 72% of it (organic replacement
# 2023-25). Output declines at 1/7.4 a year. Tax 35% plus the oil surtax (5/10/15 points above
# $66.36/$74.20/$80.73, the 2023 thresholds). Discounted at 10%, mid-year, from end-2026.
SM_2025, SEC_BRENT, TRM_YE25, R25 = 107.039, 68.64, 3757.08, 1944.0
INFLOWS, PROD_COST, DEV_COST = 483.412, 218.949, 40.983
rev_boe = INFLOWS*1e12/(R25*1e6)/TRM_YE25
cost_boe = (PROD_COST + DEV_COST)*1e12/(R25*1e6)/TRM_YE25
prod26 = 0.747*365*1000/1000   # mmboe, 747 kboed (Q3 2026 group output incl. Brava; slight overstatement of the draw)
R26 = R25 - prod26*(1 - 0.72)
d = 1/7.4
cme = G['cme']
def surtax(b): return 0.15 if b >= 80.73 else 0.10 if b >= 74.20 else 0.05 if b >= 66.36 else 0.0
def nav_usd(shift=0.0, haircut=0.0):
    tot = 0.0
    for t in range(25):
        yr = str(2027 + t)
        b = (cme[yr][0] if yr in cme else cme['2029'][0]) + shift
        q = R26*d*(1 - d)**t
        margin = rev_boe*b/SEC_BRENT - cost_boe
        tot += q*1e6*margin*(1 - 0.35 - surtax(b))/1.1**(t + 0.5)
    return tot*(1 - haircut)
S0 = G['S0']
L.append('')
L.append(f"from the 2025 20-F: revenue ${rev_boe:.1f}/boe at ${SEC_BRENT} Brent, production + development cost ${cost_boe:.1f}/boe, proved reserves {R25:,.0f} mmboe (end-2026 about {R26:,.0f})")
for lab, hc in [('as disclosed', 0.0), ('less 30% for overhead, transport tariffs already in the pipeline value, and abandonment', 0.30)]:
    n = nav_usd(0.0, hc)*S0/1e12
    val = value(latam, upstream_override=n)
    L.append(f"reserves value at the strip, {lab}: ${nav_usd(0.0, hc)/1e9:.1f} bn = COP {n:.1f} tn (upstream at {latam:.2f}x is {p27['ep']*latam:.1f}); parts ${val:.2f} an ADS, {(val + D27)/PX - 1:+.1%} with the March dividend")
txt = '\n'.join(L)
print(txt)
open(os.path.join(HERE, '..', 'results', 'multiples_and_nav.txt'), 'w').write(txt + '\n')
