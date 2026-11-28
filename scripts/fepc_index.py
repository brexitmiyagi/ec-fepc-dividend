# Monthly FEPC index. The gap between import parity and the producer income the
# ministries set (published by CREG each time it changes), times local volumes.
# Import parity = US Gulf Coast spot x TRM + a delivery adder (freight, insurance,
# port, losses) that I fit as ONE number on Q1-Q3 2026 reported accruals. Volumes are national
# (SICOM), so this is the whole fund calibrated to Ecopetrol's reported accrual: a lower bound
# for the fund if other importers also accrue.
# June-August: CREG Circular 335 shows retail unchanged, the June step was the
# wholesale margin, so producer income is held at the 4 May level until 29 Aug.
import csv, os, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
ip = [(dt.date.fromisoformat(r['effective_from']), float(r['gasoline_ip_cop_gal']), float(r['acpm_ip_cop_gal']))
      for r in csv.DictReader(open(os.path.join(DATA, 'producer_income_official_2026.csv')))]
eia = {r['month']: r for r in csv.DictReader(open(os.path.join(DATA, 'eia_products_monthly.csv')))}
trm = {}
for r in csv.DictReader(open(os.path.join(DATA, 'trm_daily_banrep.csv'))):
    trm.setdefault(r['date'][:7], []).append(float(r['cop_per_usd']))
VD, VG = 961.14e6*0.9/181/42/1e3, 1113.46e6*0.9/181/42/1e3   # kbd: national H1-26 sales from SICOM (via Somos Uno), 90% fossil share per the CREG price structure
REP = {'Q1': 1.181, 'Q2': 4.818, 'Q3': 4.084}
def ip_on(d):
    cur = ip[0]
    for row in ip:
        if row[0] <= d: cur = row
    return cur[1], cur[2]
def month_ip(y, m):
    d0 = dt.date(y, m, 1); n = ((dt.date(y + (m == 12), m % 12 + 1, 1)) - d0).days
    g = sum(ip_on(d0 + dt.timedelta(i))[0] for i in range(n)) / n
    a = sum(ip_on(d0 + dt.timedelta(i))[1] for i in range(n)) / n
    return g, a, n
NOV = dict(ulsd=4.0951, gas=2.5727)              # EIA daily, 1-17 Nov
DEC = dict(ulsd=3.7025 - 4.2756/42, gas=2.4423 + 1.785/42)   # CME Dec HO and RB plus 2026 USGC basis
def rows(adder):
    out = []
    for m in range(1, 13):
        key = f'2026-{m:02d}'
        if key in eia: u, g_ = float(eia[key]['usgc_ulsd_gal']), float(eia[key]['usgc_gasoline_gal'])
        elif m == 11: u, g_ = NOV['ulsd'], NOV['gas']
        else: u, g_ = DEC['ulsd'], DEC['gas']
        fx = sum(trm[key]) / len(trm[key]) if key in trm else 3498.46
        gip, aip, n = month_ip(2026, m)
        dz = n * VD * 1e3 * (u * 42 * fx + adder - aip * 42) / 1e12
        gz = n * VG * 1e3 * (g_ * 42 * fx + adder - gip * 42) / 1e12
        out.append((key, u, g_, fx, gip, aip, dz, gz, dz + gz))
    return out
def q_err(adder):
    r = rows(adder); q = {'Q1': r[0:3], 'Q2': r[3:6], 'Q3': r[6:9]}
    return {k: sum(x[8] for x in v) for k, v in q.items()}
best = min(range(0, 60001, 250), key=lambda a: sum((q_err(a)[k] - REP[k])**2 for k in REP))
print(f"delivery adder fitted on three quarters: COP {best:,} a barrel (${best/3550:.1f} at TRM 3,550)")
for k, v in q_err(best).items(): print(f"  {k}: index {v:.2f} vs reported {REP[k]:.2f}  ({(v/REP[k]-1)*100:+.0f}%)")
print(f"  with no adder: " + ", ".join(f"{k} {v:.2f}" for k, v in q_err(0).items()))
R = rows(best)
print("month, USGC diesel $/gal, gasoline $/gal, TRM, gasoline IP, ACPM IP (COP/gal), diesel gap, gasoline gap, total (COP tn)")
with open(os.path.join(HERE, '..', 'results', 'fepc_index_monthly.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['month', 'usgc_ulsd', 'usgc_gasoline', 'trm', 'gasoline_ip', 'acpm_ip', 'diesel_gap_tn', 'gasoline_gap_tn', 'total_tn'])
    for r in R:
        w.writerow([r[0]] + [round(x, 4) for x in r[1:]])
        print(f"  {r[0]}  {r[1]:.3f}  {r[2]:.3f}  {r[3]:,.0f}  {r[4]:,.0f}  {r[5]:,.0f}  {r[6]:+.2f}  {r[7]:+.2f}  {r[8]:+.2f}")
q4 = sum(r[8] for r in R[9:12])
print(f"Q4-26 index: {q4:.2f}; year-end receivable 11.4 + {q4:.2f} - 1.555 TES = {11.4+q4-1.555:.1f}")
# Diesel price that would close the diesel gap at November parity
u, fx = NOV['ulsd'], sum(trm['2026-11'])/len(trm['2026-11'])
par = (u*42*fx + best)/42
print(f"November diesel import parity about COP {par:,.0f}/gal vs ACPM producer income {R[10][5]:,.0f}: gap {par-R[10][5]:,.0f}/gal ({par/R[10][5]-1:+.0%})")
gpar = (NOV['gas']*42*fx + best)/42
print(f"November gasoline parity about COP {gpar:,.0f}/gal vs producer income {R[10][4]:,.0f}: gap {gpar-R[10][4]:,.0f}/gal")

# ---- Second version: a half-month pricing lag ----------------------------------
# The Q1 miss (+30%) is the big one. CREG resets producer income on a schedule and
# import parity in the fund's liquidation is built from past prices, not same-month
# spot. I can't find the ministry's exact window published, so I test the simplest
# lag: each month's parity is the average of this month's and last month's Gulf Coast
# spot. Same volumes, same official producer income, adder refitted.
# Careful: two fitted choices (lag and adder) on three quarters is not much. It is
# a better description of the past, not yet a better forecast. The Q4 report in early
# March 2027 is the first out-of-sample test for both versions.
def spot(key):
    if key in eia: return float(eia[key]['usgc_ulsd_gal']), float(eia[key]['usgc_gasoline_gal'])
    if key == '2026-11': return NOV['ulsd'], NOV['gas']
    return DEC['ulsd'], DEC['gas']
def rows_lag(adder):
    out = []
    for m in range(1, 13):
        key = f'2026-{m:02d}'; prev = f'2026-{m-1:02d}' if m > 1 else '2025-12'
        (u1, g1), (u0, g0) = spot(key), spot(prev)
        u, g_ = (u1 + u0) / 2, (g1 + g0) / 2
        fx = sum(trm[key]) / len(trm[key]) if key in trm else 3498.46
        gip, aip, n = month_ip(2026, m)
        dz = n * VD * 1e3 * (u * 42 * fx + adder - aip * 42) / 1e12
        gz = n * VG * 1e3 * (g_ * 42 * fx + adder - gip * 42) / 1e12
        out.append((key, dz + gz))
    return out
def q_err_lag(adder):
    r = rows_lag(adder)
    return {'Q1': sum(x[1] for x in r[0:3]), 'Q2': sum(x[1] for x in r[3:6]), 'Q3': sum(x[1] for x in r[6:9])}
best2 = min(range(0, 80001, 250), key=lambda a: sum((q_err_lag(a)[k] - REP[k])**2 for k in REP))
R2 = rows_lag(best2)
print(f"\nlagged version: adder COP {best2:,} a barrel")
for k, v in q_err_lag(best2).items(): print(f"  {k}: index {v:.2f} vs reported {REP[k]:.2f}  ({(v/REP[k]-1)*100:+.0f}%)")
q4b = sum(x[1] for x in R2[9:12])
print(f"Q4-26 lagged index: {q4b:.2f}; year-end receivable {11.4+q4b-1.555:.1f}; 2026 accrual {sum(x[1] for x in R2):.2f} vs spot version {sum(r[8] for r in R):.2f}")
with open(os.path.join(HERE, '..', 'results', 'fepc_index_both.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['month', 'spot_tn', 'lagged_tn'])
    for a, b in zip(R, R2): w.writerow([a[0], round(a[8], 3), round(b[1], 3)])
with open(os.path.join(HERE, '..', 'results', 'fepc_miss_log.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['quarter', 'reported_tn', 'spot_tn', 'spot_miss_pct', 'lagged_tn', 'lagged_miss_pct', 'status'])
    a, b = q_err(best), q_err_lag(best2)
    for k in REP: w.writerow([k + '-26', REP[k], round(a[k], 2), round((a[k]/REP[k]-1)*100), round(b[k], 2), round((b[k]/REP[k]-1)*100), 'in sample'])
    w.writerow(['Q4-26', '', round(q4, 2), '', round(q4b, 2), '', 'out of sample, reported ~early Mar 2027'])
