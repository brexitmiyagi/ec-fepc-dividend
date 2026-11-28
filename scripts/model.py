# The full model: segment earnings 2027-28 at the CME strip and the peso forward, dividends, DDM, SOTP,
# peers, a sensitivity grid and the target. All COP figures are trillions, local (Colombian IFRS) basis, which
# is what the dividend is voted on. 2023-25 segment history is IFRS from the 20-F (local differs by deferred tax).
from common import facts, rows, trm_on
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']; px = F['ec_ads_close_2026_11_27']
S0 = trm_on('2026-11-28')
M = {r['item']: float(r['value']) for r in rows('market_2026_11_27.csv')}
seg = {r['year']: r for r in rows('segments.csv')}
f = lambda y, k: float(seg[y][k])

# 1. peso path: covered interest parity on 5-year TES against 5-year Treasuries
carry = (1 + M['tes_5y']/100) / (1 + M['ust_5y']/100)
fx = lambda t: S0 * carry ** t            # t in years from 28 Nov 2026
print(f"peso forward: {carry-1:.2%} a year weaker; mid-2027 {fx(0.59):,.0f}, mid-2028 {fx(1.59):,.0f}, mid-2029 {fx(2.59):,.0f}")

# 2. segments
# E&P: least squares on peso Brent, 2023-26
pts = [(f(y,'brent_usd')*f(y,'trm_avg')/1000, f(y,'ep_ni')) for y in ('2023','2024','2025','2026E')]
n = len(pts); mx = sum(x for x,_ in pts)/n; my = sum(y for _,y in pts)/n
b = sum((x-mx)*(y-my) for x,y in pts)/sum((x-mx)**2 for x,_ in pts); a = my - b*mx
print(f"E&P net income = {a:.2f} + {b:.4f} x Brent in thousand COP (4 years, 2023-2026E)")
refi_mid = sum(f(y,'refining_ni') for y in ('2023','2024','2025','2026E'))/4
trans_k = f('2026E','transport_ni')/f('2026E','trm_avg')*1000   # tariffs are dollar-linked
isa = f('2026E','isa_ni')
strip = {'2027': (F['brent_strip_2027'], 0.59), '2028': (F['brent_strip_2028'], 1.59)}
proj = {}
for y, (brent, t) in strip.items():
    bc = brent*fx(t)/1000
    ep = a + b*bc
    refi = (f('2026E','refining_ni') + refi_mid)/2 if y == '2027' else refi_mid
    tr = trans_k*fx(t)/1000
    proj[y] = dict(ep=ep, refi=refi, tr=tr, isa=isa, tot=ep+refi+tr+isa, bc=bc)
    print(f"{y}: Brent ${brent} x {fx(t):,.0f} = {bc:.0f}k | E&P {ep:.2f} refining {refi:.2f} transport {tr:.2f} ISA {isa:.2f} = {ep+refi+tr+isa:.2f}")
print(f"refining mid-cycle (2023-2026E average) {refi_mid:.2f}; transport {trans_k:.3f} tn per 1,000 TRM")
to_usd = lambda tn, rate: tn*1e12/sh*ads/rate
eps = {y: to_usd(p['tot'], fx(strip[y][1])) for y, p in proj.items()}
print(f"EPS per ADS: 2027 ${eps['2027']:.2f}, 2028 ${eps['2028']:.2f} (consensus $1.82, $1.50)")

# 3. dividends, paid around May each year
ni26 = 18.467
divs = {2027: to_usd(0.60*ni26, fx(0.45)), 2028: to_usd(0.55*proj['2027']['tot'], fx(1.45)), 2029: to_usd(0.55*proj['2028']['tot'], fx(2.45))}
print("dividends per ADS: " + ", ".join(f"{y} ${d:.2f}" for y, d in divs.items()))

def ddm_in_a_year(k, d_flat=None):
    d29 = divs[2029] if d_flat is None else d_flat
    return divs[2028]/(1+k)**0.45 + d29/(1+k)**1.45 + (d29/k)/(1+k)**1.45
capm = (M['ust_7y'] + 7.08)/100
bond3 = F['bond_2034_ytm']/100 + 0.03
for k in (bond3, capm):
    print(f"DDM a year out at {k:.2%}: ${ddm_in_a_year(k):.2f}")

# 4. SOTP, equity level, on 2027E segment profit
isa_stake_cop = M['isa_market_cap_cop_tn']*M['ecopetrol_isa_stake']
pe_oil = (16.84/4.16 + 31.85/6.03)/2          # PBR and YPF 2027 consensus P/E (peers.py)
pe_reg = M['isa_market_cap_cop_tn']/2.42      # ISA's own market P/E on FY net income (TradingView), perpetual regulated proxy
# Pipelines live off Colombian barrels (7.8 years of proved reserves), so I value them as a finite stream:
# 2027E profit, falling 4% a year (2026 net production fell 4.1%), for 15 years, at the CAPM rate.
def finite(k, years, decline):
    r = (1-decline)/(1+k); return r*(1-r**years)/(1-r)
pe_pipe = finite((M['ust_7y']+7.08)/100, 15, 0.04)
print(f"pipeline multiple: finite life 15y/-4% {pe_pipe:.2f}x; 20y/-2% {finite((M['ust_7y']+7.08)/100,20,0.02):.2f}x; ISA's perpetual market P/E {pe_reg:.2f}x")
p = proj['2027']
parts = {'E&P at peer P/E': p['ep']*pe_oil, 'Refining at peer P/E': p['refi']*pe_oil,
         'Pipelines, finite life': p['tr']*pe_pipe, 'ISA stake at market': isa_stake_cop}
tot = sum(parts.values())
print(f"SOTP (peer P/E {pe_oil:.2f}x, pipelines {pe_pipe:.2f}x):")
for k_, v in parts.items(): print(f"  {k_}: COP {v:.1f} tn = ${to_usd(v, S0):.2f}/ADS")
print(f"  total COP {tot:.1f} tn = ${to_usd(tot, S0):.2f}/ADS")
ex_isa_pe = (sh/ads*px*S0/1e12 - isa_stake_cop) / (p['tot'] - p['isa'])
print(f"market cap less ISA stake, over 2027E profit ex ISA: {ex_isa_pe:.1f}x")

# 5. DIAN and the target
dian = to_usd(13.4, S0)
ddm = ddm_in_a_year(capm); sotp = to_usd(tot, S0)
for pr in (0, .25, .35, .5, 1): print(f"DIAN at {pr:.0%}: -${dian*pr:.2f}")
target = 0.5*ddm + 0.5*sotp - 0.35*dian
print(f"TARGET = 50% DDM ${ddm:.2f} + 50% SOTP ${sotp:.2f} - 35% DIAN ${0.35*dian:.2f} = ${target:.2f}; with the ${divs[2027]:.2f} dividend {(target+divs[2027])/px-1:+.1%}")

# 6. sensitivity: DDM a year out, steady-state profit (COP tn, paid at 55%, at the 2029 peso) x discount rate
print("sensitivity, DDM value a year out ($/ADS):")
print("steady COP tn | " + " | ".join(f"{k:.0%}" for k in (0.10,0.11,0.12,0.13,0.14)))
for ss in (10,12,14,16,19):
    d = to_usd(0.55*ss, fx(2.45))
    print(f"{ss:>13} | " + " | ".join(f"${ddm_in_a_year(k, d):.2f}" for k in (0.10,0.11,0.12,0.13,0.14)))

# 7. house rating rule: three discount rates, SELL/BUY bands at cost of equity -/+ 5 points
def ddm_today(k):
    return divs[2027]/(1+k)**0.45 + ddm_in_a_year(k)/(1+k)
lo, hi = 0.01, 0.6
for _ in range(100):
    m = (lo+hi)/2; lo, hi = (m, hi) if ddm_today(m) > px else (lo, m)
hist = F['ec_dividend_yield_5y_avg']/100
rates = sorted([m, hist, capm])
coe = rates[1]
print(f"discount rates: price-implied {m:.2%}, historical (5-year average dividend yield, zero growth) {hist:.2%}, CAPM {capm:.2%}; cost of equity = median {coe:.2%}")
exp_ret = (target + divs[2027])/px - 1
band = 'SELL' if exp_ret < coe-0.05 else ('BUY' if exp_ret > coe+0.05 else 'HOLD')
print(f"expected 12-month total return {exp_ret:+.1%} vs SELL below {coe-0.05:.1%}, BUY above {coe+0.05:.1%}: {band}")
print("target by pipeline multiple:")
for lab, mult in (('finite 15y/-4%', pe_pipe), ('finite 20y/-2%', finite(capm,20,0.02)), ('8x', 8.0), ("ISA's perpetual P/E", pe_reg)):
    so = to_usd(tot - p['tr']*pe_pipe + p['tr']*mult, S0)
    tg = 0.5*ddm + 0.5*so - 0.35*dian
    print(f"  {lab:<20} {mult:5.2f}x: SOTP ${so:.2f}, target ${tg:.2f}, total return {(tg+divs[2027])/px-1:+.1%}")
