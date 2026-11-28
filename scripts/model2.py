# Full driver model. Run: python model2.py. Prints every number the article uses.
# Units: COP trillion unless stated; per-ADS in USD. Local (Colombian IFRS) basis for 2026 onward.
import csv, os, math
from common import facts, rows, trm_on, trm_avg
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
F = facts(); SH = F['shares_outstanding']; ADS = F['shares_per_ads']; PX = F['ec_ads_close_2026_11_27']
S0 = trm_on('2026-11-28')
def per_ads(tn, fx): return tn*1e12/SH*ADS/fx
def mean(a): return sum(a)/len(a)
def ols(x, y):
    mx, my = mean(x), mean(y); b = sum((a-mx)*(c-my) for a, c in zip(x, y))/sum((a-mx)**2 for a in x); return my-b*mx, b

# ---------- market inputs ----------
eia = {r['month']: r for r in rows('eia_products_monthly.csv')}
cme = {'2027': (83.5833, 3.3361, 2.4728), '2028': (73.8850, 2.7432, 2.2314), '2029': (71.0592, 2.5228, 2.1758),
       '2030': (69.4992, None, None), '2031': (68.1175, None, None), '2032': (66.7008, None, None)}   # Brent, HO, RB annual averages, CME 25 Nov 2026
dec26 = (94.61, 3.7025, 2.4423)        # Jan-27 Brent (Dec loading), Dec-26 HO and RB settlements
nov = dict(brent=mean([107.39,107.03,91.84,97.96,97.83,91.03,90.16,92.14,95.42,95.17,92.90,92.94,92.88,95.17,92.76,91.20,91.80]),
           ulsd=mean([4.397,4.525,4.187,4.389,4.305,4.151,4.106,4.106,4.223,4.233,3.957,3.943,3.895,3.976,3.931,3.656,3.636]),
           gas=mean([2.857,2.903,2.684,2.713,2.735,2.557,2.538,2.538,2.582,2.551,2.463,2.462,2.417,2.482,2.472,2.373,2.409]))
print(f"November to date (EIA daily, 17 days): Brent {nov['brent']:.2f}, USGC ULSD {nov['ulsd']:.3f}, USGC gasoline {nov['gas']:.3f}")
carry = (1+0.1293)/(1+0.0474)
def fwd(t): return S0*carry**t

# ---------- peso-oil link (monthly, 2021 to Oct 2026) ----------
trm_m = {}
for r in rows('trm_daily_banrep.csv'):
    trm_m.setdefault(r['date'][:7], []).append(float(list(r.values())[1]))
brent_full = {r['month']: float(r['brent']) for r in rows('eia_brent_monthly_full.csv')}
trm_long = {r['month']: float(r['trm_avg']) for r in rows('trm_monthly_2005_2026.csv')}
def elasticity(start, end):
    ms = [m for m in sorted(trm_long) if start <= m <= end and m in brent_full]
    x = [math.log(brent_full[b]/brent_full[a]) for a, b in zip(ms, ms[1:])]
    y = [math.log(trm_long[b]/trm_long[a]) for a, b in zip(ms, ms[1:])]
    return ols(x, y)[1], len(x)
for s_, e_ in (('2005-01', '2026-10'), ('2014-01', '2020-12'), ('2021-01', '2026-10')):
    bb, n = elasticity(s_, e_); print(f"peso elasticity to Brent {s_} to {e_}: {bb:+.3f} (n={n})")
beta_long, _ = elasticity('2005-01', '2026-10'); beta_recent, _ = elasticity('2021-01', '2026-10')
beta = beta_recent   # the main case uses the 2021-2026 link; scenarios also show the long one

# ---------- surtax (Art. 240 ET, Law 2277): Brent deflated by US CPI, percentiles 30/45/60 of prior 120 months ----------
cpi = {}
with open(os.path.join(DATA, 'us_cpi_fred_cpiaucsl.csv')) as f:
    for r in csv.DictReader(f):
        if r['CPIAUCSL']: cpi[r['observation_date'][:7]] = float(r['CPIAUCSL'])
base_cpi = cpi[max(cpi)]
def pct(a, p):
    a = sorted(a); k = (len(a)-1)*p/100; f = math.floor(k); c = min(f+1, len(a)-1); return a[f]+(a[c]-a[f])*(k-f)
def surtax(year, brent_avg_nominal):
    months = [f"{y}-{m:02d}" for y in range(year-10, year) for m in range(1, 13)]
    real = [brent_full[m]*base_cpi/cpi[m] for m in months if m in brent_full and m in cpi]
    p30, p45, p60 = pct(real, 30), pct(real, 45), pct(real, 60)
    b = brent_avg_nominal   # in today's dollars (approximation: forward prices are nominal, close to today's)
    s = 0 if b < p30 else 0.05 if b < p45 else 0.10 if b < p60 else 0.15
    return s, (p30, p45, p60)
for yr, b in (('2026', 96.2), ('2027', cme['2027'][0]), ('2028', cme['2028'][0])):
    s, th = surtax(int(yr), b)
    print(f"surtax {yr}: Brent {b:.1f} vs thresholds p30 {th[0]:.1f} / p45 {th[1]:.1f} / p60 {th[2]:.1f} (Oct-2026 dollars) -> {s:.0%}")

# ---------- E&P unit economics, fitted on five periods ----------
Q = {r['period']: r for r in rows('quarterly_drivers.csv')}
def period_trm(p): return mean([mean(trm_m[m]) for m in Q[p]['months'].split(';')])
def period_days(p): return 30.42*len(Q[p]['months'].split(';'))
X, Y = [], []
for p in ('H1-25', 'Q3-25', 'Q4-25', 'H1-26', 'Q3-26'):
    fx = period_trm(p); bbl = period_days(p)*float(Q[p]['net_prod_kboed'])*1e3
    X.append(float(Q[p]['crude_basket_usd'])*fx); Y.append(float(Q[p]['ep_ebitda'])*1e9/bbl)
a_ep, b_ep = ols(X, Y)
res = [yy-(a_ep+b_ep*xx) for xx, yy in zip(X, Y)]
print(f"E&P EBITDA per boe (COP) = {a_ep:,.0f} + {b_ep:.3f} x crude basket in COP; residuals {[round(r) for r in res]}")
COP_INFL = 0.045   # Colombian cost inflation assumption (2026 run-rate ~5%, target 3%)
def ep_ebitda(brent, diff, kboed, fx, days=365, years_out=0.0):
    # cash cost per boe (the intercept): half dollar-linked (dilution, imported services), half peso costs inflating
    cost = a_ep*(0.5*fx/3455.2 + 0.5*(1+COP_INFL)**years_out)
    return days*kboed*1e3*(cost+b_ep*(brent+diff)*fx)/1e12
EP_FIXED = 14.08   # D&A + finance cost + other, from 2025 (EBITDA 22.30, NI 5.34, no surtax): NI=(EBITDA-F)x0.65
def ep_ni(ebitda, s, frac=1.0, wealth=0.0, prod=720.0, fx=4052.3):
    fixed = 11.10*prod/720.0 + (EP_FIXED-11.10)*fx/4052.3     # D&A scales with barrels; finance cost is mostly dollar debt
    return (ebitda-fixed*frac)*(1-0.35-s) - wealth
print(f"check 9M26: E&P NI model {ep_ni(23.583, 0.15, 0.75, prod=719.8, fx=3455.2):.2f} before wealth tax vs reported 5.96 (wealth tax about 0.9 tn group-wide in 9M)")

# ---------- refining: integrated margin vs USGC crack index ----------
def crack(months):
    d = [eia[m] for m in months]
    dz = mean([float(r['usgc_ulsd_gal'])*42-float(r['brent']) for r in d]); gz = mean([float(r['usgc_gasoline_gal'])*42-float(r['brent']) for r in d])
    return 0.59*dz+0.41*gz, dz, gz
mx_, my_ = [], []
for p in ('Q3-25', 'Q4-25', 'Q2-26', 'Q3-26'):
    c, _, _ = crack(Q[p]['months'].split(';')); mx_.append(c); my_.append(float(Q[p]['integrated_margin_usd']))
a_rf, b_rf = ols(mx_, my_)
print(f"integrated margin = {a_rf:.2f} + {b_rf:.3f} x crack index (59% diesel, 41% gasoline, USGC); points {[(round(c,1),m) for c,m in zip(mx_,my_)]}")
basis_d = mean([float(eia[m]['usgc_ulsd_gal'])-float(eia[m]['nyh_ulsd_gal']) for m in eia if m.startswith('2026')])*42
basis_g = mean([float(eia[m]['usgc_gasoline_gal'])-float(eia[m]['nyh_gasoline_gal']) for m in eia if m.startswith('2026')])*42
def fwd_crack(yr):
    b, ho, rb = cme[yr]; dz = ho*42+basis_d-b; gz = rb*42+basis_g-b; return 0.59*dz+0.41*gz, dz, gz
REF_CASH_COP = 22750   # COP per bbl, 9M26 refining cash cost (Table 15)
def ref_ebitda(margin, kbd, fx, days=365, years_out=0.0): return days*kbd*1e3*(margin*fx-REF_CASH_COP*(1+COP_INFL)**years_out)/1e12
# calibrate an 'other' adjustment on Q3-26: modelled vs reported
q3 = ref_ebitda(45.6, 411.8, period_trm('Q3-26'), 92)
ADJ = 4.125/q3
print(f"refining Q3-26 modelled {q3:.2f} vs reported 4.13; scale {ADJ:.3f}")
def ref_ni(ebitda, frac=1.0): return (ebitda-2.087*frac)*0.5594      # fitted on 2025 (EBITDA 1.34, NI -0.42) and 9M26 (9.12, 4.23)
for yr in ('2027', '2028', '2029'):
    c, dz, gz = fwd_crack(yr); print(f"forward cracks {yr}: diesel {dz:.1f}, gasoline {gz:.1f}, index {c:.1f} -> margin ${a_rf+b_rf*c:.1f}")
print(f"basis USGC-NYH 2026: diesel {basis_d:+.1f}, gasoline {basis_g:+.1f} $/bbl")

# ---------- FEPC tracker: calibrate effective producer income on 2026 quarters ----------
VD, VG = 961.14e6*0.9/181/42/1e3, 1113.46e6*0.9/181/42/1e3   # kbd, fossil share (90%) of national H1-26 sales (SICOM via Somos Uno)
ADDER = 28000   # COP/bbl delivery cost on top of Gulf Coast spot (freight, insurance, port, losses), fitted in fepc_index.py on Q1-Q3 2026
def gap(months, kd, kg):
    tot = 0
    for m in months:
        r = eia[m] if m in eia else None
        fx = mean(trm_m[m]); days = 30.42
        dz = (float(r['usgc_ulsd_gal'])*42*fx) if r else None; gz = (float(r['usgc_gasoline_gal'])*42*fx) if r else None
        tot += days*1e3*(VD*(dz+ADDER-kd)+VG*(gz+ADDER-kg))
    return tot/1e12
# Producer income is set by the ministries and published by CREG (data/producer_income_official_2026.csv).
# Earlier versions fitted it and got diesel and gasoline the wrong way round. fepc_index.py checks the
# official numbers against the reported accruals with nothing fitted: Q1 +27%, Q2 0%, Q3 +11%.
KD, KG = 6296.22*42, 10790.85*42   # ACPM and gasoline producer income from 2 Oct 2026, COP per barrel
for p in ('Q1-26', 'Q2-26', 'Q3-26'):
    print(f"FEPC {p} at October producer income (for reference only; fepc_index.py uses each month's): {gap(Q[p]['months'].split(';'), KD, KG):.2f} vs reported {float(Q[p]['fepc_accrual']):.2f}")
print(f"official producer income from 2 Oct 2026: ACPM COP {KD/42:,.0f}/gal, gasoline COP {KG/42:,.0f}/gal (CREG Circulars 358 and 360)")
fx_oct = mean(trm_m['2026-10']); fx_nov = mean(trm_m['2026-11'])
def month_gap(ulsd, gas, fx, days): return days*1e3*(VD*(ulsd*42*fx+ADDER-KD)+VG*(gas*42*fx+ADDER-KG))/1e12
oct_ = month_gap(4.78, 3.341, fx_oct, 31); nov_ = month_gap(nov['ulsd'], nov['gas'], fx_nov, 30)
dec_ = month_gap(dec26[1]+basis_d/42, dec26[2]+basis_g/42, S0, 31)
q4_fepc = oct_+nov_+dec_
fepc_ye = 11.4+q4_fepc-1.555
print(f"FEPC Q4-26 tracker: Oct {oct_:.2f}, Nov {nov_:.2f}, Dec {dec_:.2f} = {q4_fepc:.2f}; year-end 11.4 + {q4_fepc:.2f} - 1.555 (15 Dec TES) = {fepc_ye:.1f}")
def fepc_year(yr, fx, close=0.0):
    b, ho, rb = cme[yr]
    return max(0, 365*1e3*(VD*((ho*42+basis_d)*fx+ADDER-KD*(1+close))+VG*((rb*42+basis_g)*fx+ADDER-KG*(1+close)))/1e12)

# ---------- Q4 2026 build ----------
brent_q4 = mean([123.93, nov['brent'], dec26[0]]); fx_q4 = mean([fx_oct, fx_nov, S0])
diff = -8.3
ep_q4 = ep_ebitda(brent_q4, diff, 728.4, fx_q4, 92)
cq4 = 0.59*mean([4.78*42-123.93, nov['ulsd']*42-nov['brent'], dec26[1]*42+basis_d-dec26[0]])+0.41*mean([3.341*42-123.93, nov['gas']*42-nov['brent'], dec26[2]*42+basis_g-dec26[0]])
m_q4 = a_rf+b_rf*cq4
rf_q4 = ref_ebitda(m_q4, 415, fx_q4, 92)*ADJ
tr_q4 = 7.387/3*fx_q4/period_trm('Q3-26')*1.0     # Q3 run-rate, peso-adjusted
isa_q4 = 6.874/3
ebitda_q4 = ep_q4+rf_q4+tr_q4+isa_q4
ni_q4 = ep_ni(ep_q4, 0.15, 0.25, prod=728.4, fx=fx_q4) + ref_ni(rf_q4, 0.25) + 0.926*fx_q4/period_trm('Q3-26') + 0.162
ni26 = 13.709+ni_q4
print(f"Q4-26: Brent {brent_q4:.1f}, TRM {fx_q4:,.0f}, crack index {cq4:.1f} -> margin ${m_q4:.1f}; EBITDA E&P {ep_q4:.2f} refining {rf_q4:.2f} transport {tr_q4:.2f} ISA {isa_q4:.2f} = {ebitda_q4:.2f}; NI {ni_q4:.2f}")
print(f"2026E net income {ni26:.2f} (9M 13.71 + Q4 {ni_q4:.2f}); EBITDA {47.003+ebitda_q4:.1f}")

# ---------- 2027-2032 projection ----------
def project(brent_shift=0.0, fx_mult=1.0, diff27=-8.3, diff_lr=-6.0, decline=0.01, prod27=725.0, close_gap=0.0):
    out = {}
    for i, yr in enumerate(('2027', '2028', '2029', '2030', '2031', '2032')):
        t = 0.59+i
        b = cme[yr][0]+brent_shift
        fx = fwd(t)*fx_mult*math.exp(beta*math.log(b/cme[yr][0]))
        prod = prod27*(1-decline)**i
        d = diff27 if yr == '2027' else diff_lr
        ep = ep_ebitda(b, d, prod, fx, years_out=t)
        s, _ = surtax(int(yr), b)
        if cme[yr][1]:
            c = 0.59*(cme[yr][1]*42+basis_d-cme[yr][0])+0.41*(cme[yr][2]*42+basis_g-cme[yr][0])
            lastc = c
        else:
            c = lastc
        rf = ref_ebitda(a_rf+b_rf*c, 415, fx, years_out=t)*ADJ
        tr = 9.85*fx/3455.2                 # 2026E transport EBITDA, dollar tariffs indexed ~3%/yr offset by ~3%/yr volume decline
        isa_e = 9.2*(1+COP_INFL)**t
        ebitda = ep+rf+tr+isa_e
        ni = ep_ni(ep, s, 1.0, prod=prod, fx=fx) + ref_ni(rf) + 3.921*fx/3455.2 + 0.687*(1+COP_INFL)**t
        out[yr] = dict(b=b, fx=fx, prod=prod, ep=ep, rf=rf, tr=tr, isa=isa_e, ebitda=ebitda, ni=ni, s=s,
                       eps=per_ads(ni, fx), fepc=fepc_year(yr, fx, close_gap) if cme[yr][1] else 0.0)
    return out
P = project()
for yr, p in P.items():
    print(f"{yr}: Brent {p['b']:.1f} TRM {p['fx']:,.0f} prod {p['prod']:.0f} surtax {p['s']:.0%} | EBITDA E&P {p['ep']:.1f} ref {p['rf']:.1f} pipe {p['tr']:.1f} ISA {p['isa']:.1f} = {p['ebitda']:.1f} | NI {p['ni']:.1f} EPS ${p['eps']:.2f} | FEPC accrual {p['fepc']:.1f}")

# sensitivities, 2027
base = P['2027']
up = project(brent_shift=1.0)['2027']
print(f"sensitivity 2027: +$1 Brent = EBITDA {up['ebitda']-base['ebitda']:+.2f} tn, net income {up['ni']-base['ni']:+.2f} tn, EPS {up['eps']-base['eps']:+.3f} $/ADS (peso moves with oil at the fitted elasticity)")
up0 = project(brent_shift=1.0, fx_mult=math.exp(-beta*math.log((cme['2027'][0]+1)/cme['2027'][0])))['2027']
print(f"  holding the peso fixed: EBITDA {up0['ebitda']-base['ebitda']:+.2f}, NI {up0['ni']-base['ni']:+.2f}, EPS {up0['eps']-base['eps']:+.3f}")

# ---------- cash bridge 2027-2028 ----------
CAPEX, NCI_DIV, NCI, DA, CASH = 25.0, 2.9, 3.8, 15.5, 16.3
nd_sep = 119.515-16.252
q4_ffo = ni_q4+0.95+3.9
q4_cash_capex = 25.0-13.197 if False else 6.0
nd26 = nd_sep - (q4_ffo - (q4_fepc-1.555) - q4_cash_capex - 0.3)
ebitda26 = 47.003+ebitda_q4
print(f"net debt Sep-26 {nd_sep:.1f} -> YE26 {nd26:.1f}; gross/EBITDA {(nd26+CASH)/ebitda26:.2f}x")
def bridge(Pj, payout27=0.60, offset=False, collect_lag=True, label=''):
    nd = nd26; fepc_bal = fepc_ye; lines = []
    for yr, ni_prev, payout in (('2027', ni26, payout27), ('2028', Pj['2027']['ni'], 0.55)):
        p = Pj[yr]
        ffo = p['ni']+NCI+DA
        div_total = payout*ni_prev
        nation = div_total*0.8849; minority = div_total-nation
        collect = fepc_bal if collect_lag else 0.0
        offs = min(nation, collect) if offset else 0.0
        cash_collect = collect-offs
        d_fepc = p['fepc']-cash_collect      # an offset settles the FEPC without cash
        ocf = ffo-d_fepc
        ec_div_cash = minority+(nation-offs)
        fcf = ocf-CAPEX-NCI_DIV-ec_div_cash
        nd -= fcf
        fepc_bal = fepc_bal+p['fepc']-collect
        lines.append((yr, ffo, p['fepc'], collect, offs, ocf, CAPEX, NCI_DIV, ec_div_cash, fcf, nd, (nd+CASH)/p['ebitda'], fepc_bal))
    print(f"cash bridge {label}:")
    for l in lines:
        print(f"  {l[0]}: FFO {l[1]:.1f} | FEPC accrued {l[2]:.1f}, collected {l[3]:.1f} (offset {l[4]:.1f}) | OCF {l[5]:.1f} | capex -{l[6]:.1f} | minority divs -{l[7]:.1f} | EC dividends in cash -{l[8]:.1f} | FCF {l[9]:+.1f} | net debt {l[10]:.1f} | gross debt/EBITDA {l[11]:.2f}x | FEPC owed {l[12]:.1f}")
    return lines
B1 = bridge(P, 0.60, offset=False, label='60% payout, Treasury pays prior-year FEPC in TES during the year')
B2 = bridge(P, 0.60, offset=True, label='60% payout, Nation nets its dividend against the FEPC')
P_noTES = bridge(P, 0.60, offset=False, collect_lag=False, label='60% payout, Treasury pays nothing')

for l in B1:
    fcfe = l[9]+l[8]
    print(f"FCFE {l[0]} (FCF before Ecopetrol's own dividend) {fcfe:.1f} tn = ${per_ads(fcfe, fwd(0.5)):.2f}/ADS vs dividend paid {l[8]:.1f} tn")
# leverage at end-2027 and end-2028 by 2027 payout and FEPC collection (2028 payout 55%)
def lev(po, collect_lag):
    nd = nd26; bal = fepc_ye; out = []
    for yr, ni_prev, p_ in (('2027', ni26, po), ('2028', P['2027']['ni'], 0.55)):
        p = P[yr]; collect = bal if collect_lag else 0.0
        fcf = (p['ni']+NCI+DA)-(p['fepc']-collect)-CAPEX-NCI_DIV-p_*ni_prev
        nd -= fcf; bal = bal+p['fepc']-collect; out.append((nd+CASH)/p['ebitda'])
    return out
print("gross debt/EBITDA by 2027 payout (end-2027 / end-2028), ceiling 2.5x:")
for po in (0.493, 0.55, 0.60, 0.65, 0.77, 0.92):
    a_, b_ = lev(po, True), lev(po, False)
    print(f"  payout {po:.0%}: Treasury pays prior year {a_[0]:.2f}x / {a_[1]:.2f}x | Treasury pays nothing {b_[0]:.2f}x / {b_[1]:.2f}x")
# ---------- valuation ----------
CAPM = (4.82+7.08)/100
def dividends(Pj, payout27=0.60, payout=0.55, ni_2026=None):
    ni_2026 = ni26 if ni_2026 is None else ni_2026
    d = {2027: per_ads(payout27*ni_2026, fwd(0.45))}
    yrs = list(Pj)
    for i, yr in enumerate(yrs[:-1]):
        d[int(yr)+1] = per_ads(payout*Pj[yr]['ni'], Pj[yrs[i+1]]['fx']*fwd(0.45+i+1)/fwd(0.59+i+1))
    return d
TERM_G = -0.02   # dollar dividend falls 2% a year after 2032: organic reserve replacement was 72% over 2023-25 (reserves_organic.py), which alone would shrink reserves 3.8% a year; I take half
def ddm(divs, k, at=1.0):
    # value a year from now (t=at), dividends paid around May each year
    v = 0.0
    for y, dv in divs.items():
        t = (y-2027)+0.45-at
        if t > 0: v += dv/(1+k)**t
    last = max(divs); tl = (last-2027)+0.45-at
    v += divs[last]*(1+TERM_G)/(k-TERM_G)/(1+k)**tl
    return v
NATION_BUDGET_27 = 8.389   # COP tn, Ecopetrol dividends to the Nation in 2027: MFMP 2026 (CARF Cuadro 5) and PGN 2027 budget annex ($8.390 mm)
PAYOUT27 = NATION_BUDGET_27/0.8849/ni26
print(f"Treasury budget: Nation gets COP {NATION_BUDGET_27} tn in 2027 -> total dividend {NATION_BUDGET_27/0.8849:.2f} tn = COP {NATION_BUDGET_27/0.8849*1e12/SH:.0f}/share = {PAYOUT27:.1%} of my 2026E profit; 60% payout would mean the Treasury expects COP {NATION_BUDGET_27/0.8849/0.60:.1f} tn of profit")
D = dividends(P, payout27=PAYOUT27)
print("dividends $/ADS: " + ", ".join(f"{y} {d:.2f}" for y, d in D.items()))
v_ddm = ddm(D, CAPM)
print(f"DDM a year out at {CAPM:.2%}, terminal growth {TERM_G:+.0%}: ${v_ddm:.2f}")
def implied(divs):
    lo, hi = 0.01, 0.6
    for _ in range(80):
        m = (lo+hi)/2
        today = divs[2027]/(1+m)**0.45 + ddm({y: d for y, d in divs.items() if y > 2027}, m, at=0.0) if False else sum(dv/(1+m)**((y-2027)+0.45) for y, dv in divs.items()) + divs[max(divs)]*(1+TERM_G)/(m-TERM_G)/(1+m)**((max(divs)-2027)+0.45)
        lo, hi = (m, hi) if today > PX else (lo, m)
    return m
print(f"price-implied return: {implied(D):.2%}")

# SOTP cross-check on 2027E: equity level, segment profit attributable
p27 = P['2027']; fx27 = p27['fx']
ep_ni27 = ep_ni(p27['ep'], p27['s'], 1.0, prod=p27['prod'], fx=fx27); rf_ni27 = ref_ni(p27['rf']); tr_ni27 = 3.921*fx27/3455.2
pe_oil = (16.84/4.16+31.85/6.03)/2
pipe_mult = sum((1/(1+CAPM))**t for t in range(1, 16))      # flat dollar profit for 15 years: tariffs +3%/yr vs volumes -3%/yr
isa_mkt = 28.58*0.514
isa_acq_debt = 3.64e9*S0/1e12     # USD 3.6bn paid in 2021 (COP 14.2 tn), refinanced inside Ecopetrol S.A.
parts = {'E&P': ep_ni27*pe_oil, 'Refining': rf_ni27*pe_oil, 'Pipelines': tr_ni27*pipe_mult, 'ISA stake at market': isa_mkt}
tot = sum(parts.values())
print(f"SOTP 2027E (peer P/E {pe_oil:.2f}x, pipelines {pipe_mult:.2f}x = 15 years flat at {CAPM:.1%}):")
for k_, v in parts.items(): print(f"   {k_}: {v:.1f} tn = ${per_ads(v, S0):.2f}")
print(f"   total ${per_ads(tot, S0):.2f}; less ISA acquisition debt if it sits in the ISA segment ({isa_acq_debt:.1f} tn): ${per_ads(tot-isa_acq_debt, S0):.2f}")
print(f"   ISA segment finance cost 2025: 4.05 tn vs ISA's own interest paid 2.25 tn (20-F) -> the gap is consistent with the acquisition debt sitting there")

# DIAN
dian = per_ads(13.4, S0)

# scenarios: Brent and peso together. Odds from CME options (WTI Dec-27 smile moved onto Brent,
# 25 Nov 2026 settlements, options_implied_odds.py): risk-neutral, so they lean to the downside.
ODDS_OPT = {'Bear': 0.396, 'Base': 0.266, 'Bull': 0.338}
ODDS_MINE = {'Bear': 0.25, 'Base': 0.50, 'Bull': 0.25}
SHIFT = {'Bear': -15.0, 'Base': 0.0, 'Bull': 15.0}
res = {}
for bname, bval in (('peso link since 2021', beta_recent), ('peso link 2005-2026', beta_long)):
    beta = bval
    for name, shift in SHIFT.items():
        Pj = project(brent_shift=shift); Dj = dividends(Pj, payout27=PAYOUT27)
        res[(bname, name)] = (Pj['2027']['fx'], Pj['2027']['ni'], Pj['2028']['ni'], ddm(Dj, CAPM))
        print(f"{bname:22s} {name}: Brent {shift:+.0f}; 2027 TRM {Pj['2027']['fx']:,.0f}; NI 2027 {Pj['2027']['ni']:.1f}, 2028 {Pj['2028']['ni']:.1f}; DDM a year out ${res[(bname, name)][3]:.2f}")
beta = beta_recent    # main case uses the recent link: the article says the peso no longer cushions oil
for bname in ('peso link since 2021', 'peso link 2005-2026'):
    for oname, odds in (('options odds', ODDS_OPT), ('my 25/50/25', ODDS_MINE)):
        w = sum(odds[n]*res[(bname, n)][3] for n in SHIFT)
        print(f"weighted DDM, {bname}, {oname}: ${w:.2f}")
w_ddm = sum(ODDS_OPT[n]*res[('peso link since 2021', n)][3] for n in SHIFT)
P = project(); D = dividends(P, payout27=PAYOUT27)
sotp_net = per_ads(tot-isa_acq_debt, S0)
target = 0.5*w_ddm + 0.5*sotp_net - 0.35*dian
exp_ret = (target + D[2027])/PX - 1
print(f"MAIN: options odds, recent peso link, Treasury-budget payout {PAYOUT27:.1%}: weighted DDM ${w_ddm:.2f}; SOTP ${sotp_net:.2f}; target ${target:.2f}; March dividend ${D[2027]:.2f}; total return {exp_ret:+.1%}")
print(f"cash value alone (DDM less DIAN) ${w_ddm-0.35*dian:.2f}: {(w_ddm-0.35*dian+D[2027])/PX-1:+.1%}")
print(f"cross-check SOTP ${sotp_net:.2f} to ${per_ads(tot, S0):.2f}")
coe = sorted([implied(D), 0.1439, CAPM])[1]
band = 'SELL' if exp_ret < coe-0.05 else ('BUY' if exp_ret > coe+0.05 else 'HOLD')
print(f"house rule: cost of equity {coe:.2%} (median of implied {implied(D):.2%}, historical 14.39%, CAPM {CAPM:.2%}); SELL below {coe-0.05:.1%}, BUY above {coe+0.05:.1%} -> {band}")
# HOLD threshold: whole strip shift where the target return reaches the SELL line
def tgt_at(sh):
    Pj = project(brent_shift=sh); Dj = dividends(Pj, payout27=PAYOUT27); v = ddm(Dj, CAPM)
    p27 = Pj['2027']; fx = p27['fx']
    parts = ep_ni(p27['ep'], p27['s'], 1.0, prod=p27['prod'], fx=fx)*pe_oil + ref_ni(p27['rf'])*pe_oil + 3.921*fx/3455.2*pipe_mult + isa_mkt - isa_acq_debt
    t = 0.5*v + 0.5*per_ads(parts, S0) - 0.35*dian
    return t, (t + Dj[2027])/PX - 1
for sh in (0, 5, 10, 15, 20, 25):
    t, r = tgt_at(sh); print(f"  strip {sh:+d}: 2027 Brent {cme['2027'][0]+sh:.1f}, target ${t:.2f}, return {r:+.1%}")
# what Brent shift reproduces the Street's EPS
for yr, street in (('2027', 1.82), ('2028', 1.50)):
    lo, hi = -40.0, 20.0
    for _ in range(60):
        m = (lo+hi)/2
        lo, hi = (lo, m) if project(brent_shift=m)[yr]['eps'] > street else (m, hi)
    print(f"Street {yr} EPS ${street} = my model with the whole strip {m:+.1f} (Brent {cme[yr][0]+m:.1f})")
# sensitivity grid: DDM a year out by discount rate and terminal dollar growth
print("grid, DDM a year out ($/ADS), rows terminal growth, columns discount rate:")
for g in (-0.04, -0.02, 0.0, 0.02):
    TERM_G = g
    print(f"  g {g:+.0%}: " + " | ".join(f"{k:.0%} ${ddm(D, k):.2f}" for k in (0.10, 0.11, 0.12, 0.13, 0.14)))
TERM_G = -0.02
