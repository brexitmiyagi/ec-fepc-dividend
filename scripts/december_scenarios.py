# The December fuel decision, three ways, and what each does to the 2027 fund bill.
# History used for the odds (judgement, stated): on 29 Aug 2024 the ministries raised diesel by
# COP 1,904 a gallon (Resolution 40350); after a four-day truckers' strike they settled on COP 800
# in two steps (400 then 400 from 1 Dec 2024) and suspended further rises (La Republica, 6 Sep 2024).
# In 2026 diesel producer income rose 4.6% from January (6,021) to October (6,296).
import os, io, contextlib, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HERE, 'model2.py'))
G = g['fepc_year'].__globals__
VD, VG, ADDER, cme, basis_d, basis_g = G['VD'], G['VG'], G['ADDER'], G['cme'], G['basis_d'], G['basis_g']
fx27 = G['P']['2027']['fx']; e27 = G['P']['2027']['ebitda']
gas_ip, dsl_ip = 10790.85, 6296.22
b, ho, rb = cme['2027']
par_d = ((ho*42 + basis_d)*fx27 + ADDER)/42; par_g = ((rb*42 + basis_g)*fx27 + ADDER)/42
print(f"2027 import parity at the strip: diesel COP {par_d:,.0f}/gal, gasoline COP {par_g:,.0f}/gal (producer income {dsl_ip:,.0f} / {gas_ip:,.0f})")
def accrual(avg_dsl_ip):
    return 365*1e3*42*(VD*(par_d - avg_dsl_ip) + VG*(par_g - gas_ip))/1e12
steps = list(range(1, 14))   # Dec-26 to Dec-27
# Odds revised 28 Nov 2026 for the new government's record: diesel frozen since the 10 Aug earthquake; on
# 1 Oct the president reversed a COP 46 gasoline rise on X; November frozen; the ministries say they will
# "evaluate" December. A targeted end of the diesel subsidy for private, official and diplomatic vehicles
# (government estimate COP 0.698 tn a year to the fund) is under study with no date.
TARGETED = 0.698
scen = {
    'Frozen': (0.60, dsl_ip),
    'Frozen, private and official vehicles to parity': (0.20, None),
    'One COP 400 rise in December': (0.15, dsl_ip + 400),
    'COP 400 a month toward parity': (0.05, min(par_d, dsl_ip + 400*sum(range(2, 14))/12)),
}
base = accrual(dsl_ip); budget = 8.389; ebitda_lev_base = 2.01
ev = 0
for n, (p, ip) in scen.items():
    a = accrual(dsl_ip) - TARGETED if ip is None else accrual(ip); ip = dsl_ip if ip is None else ip
    ev += p*a
    print(f"{n:32s} p={p:.0%}: avg 2027 diesel producer income COP {ip:,.0f} -> 2027 accrual COP {a:.1f} tn ({a/2123*100:.2f}% of GDP); "
          f"Ecopetrol gross debt/EBITDA end-2027 about {ebitda_lev_base + (a-base)/e27:.2f}x")
print(f"probability-weighted 2027 accrual COP {ev:.1f} tn. Plan assumes the fund runs a 0.3% of GDP surplus in 2027.")
print(f"The 2026 bill due in 2027 (Ecopetrol-calibrated) is about COP {10.083 + G['q4_fepc']:.1f} tn; the budgeted dividend is COP {budget} tn; netting leaves COP {10.083 + G['q4_fepc'] - budget:.1f} tn for cash or TES.")

# Management's own 2027 number. With the Q2 2026 results Ecopetrol guided a 2027 FEPC accrual of
# COP 1-3 trillion at USD 72 Brent (Investing.com's Spanish write-up of the call; the release itself gives
# only the 2026 range). Same calculation with the 2027 product strip scaled to USD 72 Brent, frozen prices.
k = 72/b
pd72 = ((ho*k*42 + basis_d)*fx27 + ADDER)/42; pg72 = ((rb*k*42 + basis_g)*fx27 + ADDER)/42
a72 = 365*1e3*42*(VD*(pd72 - dsl_ip) + VG*(pg72 - gas_ip))/1e12
print(f"At USD 72 Brent (strip scaled from {b:.1f}), prices frozen: diesel parity COP {pd72:,.0f}, gasoline {pg72:,.0f}; 2027 accrual COP {a72:.1f} tn vs management's 1-3")
for be in (60, 65, 72):
    kk = be/b; pdx = ((ho*kk*42 + basis_d)*fx27 + ADDER)/42; pgx = ((rb*kk*42 + basis_g)*fx27 + ADDER)/42
    print(f"  Brent {be}: accrual {365*1e3*42*(VD*(pdx - dsl_ip) + VG*(pgx - gas_ip))/1e12:.1f} tn")
