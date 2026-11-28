# What has the late payment cost Ecopetrol? The fund's balance is money Ecopetrol has already earned and
# booked, waiting for the Treasury. I charge it the BanRep 1-year zero-coupon TES rate, the Treasury's own
# cost of 1-year money, on the average balance in each period (straight line between the reported
# balances), and set against it the one explicit compensation I can find: COP 128 bn for carrying the
# 1Q25 balance of COP 1.555 tn from 1 April to 15 December 2026, netted against the Nation's dividend
# under Article 85 of Law 2559 (H1 2026 6-K, note 7). Nothing earlier is disclosed as interest.
# This is gross: some balance is normal working capital, because the fund settles a quarter in arrears
# even when it pays on time. The second column takes one quarter's lag out as "normal".
import os, csv
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
bal = [(date.fromisoformat(r['date']), float(r['fepc_receivable_cop_tn'])) for r in csv.DictReader(open(os.path.join(D, 'fepc_receivable.csv')))]
z = {r['date'][:7]: float(r['zero_1y'])/100 for r in csv.DictReader(open(os.path.join(D, 'banrep_tes_zero_monthly_2010_2026.csv')))}
SHARES, NATION = 41_116_694_690, 36_384_788_417
MIN = 1 - NATION/SHARES
COMP = 0.128   # tn, 2026, Article 85

def avg_rate(a, b):
    keys = sorted(k for k in z if a.strftime('%Y-%m') <= k <= b.strftime('%Y-%m'))
    return sum(z[k] for k in keys)/len(keys)

L = ["period                 avg balance (tn)  1y TES zero   carry cost (tn)   beyond one quarter's lag (tn)"]
tot = tot_x = 0.0
for (d0, b0), (d1, b1) in zip(bal, bal[1:]):
    yrs = (d1 - d0).days/365.25
    avg = (b0 + b1)/2
    r = avg_rate(d0, d1)
    cost = avg*r*yrs
    # one quarter of normal lag: a quarter of the year's accrual. Proxy the year's accrual by the
    # larger of the two balances (each year-end balance is roughly the year's unpaid accrual).
    normal = max(b0, b1)/4
    cost_x = max(avg - normal, 0)*r*yrs
    tot += cost; tot_x += cost_x
    L.append(f"{d0} to {d1}   {avg:6.2f}            {r:6.2%}       {cost:6.2f}            {cost_x:6.2f}")
L.append('')
L.append(f"total Dec 2021 to Sep 2026: {tot:.2f} tn gross, {tot_x:.2f} tn beyond a quarter's lag")
L.append(f"explicit compensation received: {COMP:.3f} tn (2026 only) -> uncompensated {tot - COMP:.2f} tn gross, {tot_x - COMP:.2f} tn beyond a quarter")
L.append(f"minorities own {MIN:.2%}: their share of the uncompensated cost {MIN*(tot - COMP):.2f} tn gross, {MIN*(tot_x - COMP):.2f} tn beyond a quarter")
L.append(f"per share COP {(tot - COMP)*1e12/SHARES:.0f} gross, COP {(tot_x - COMP)*1e12/SHARES:.0f} beyond a quarter")
days = (date(2026, 12, 15) - date(2026, 4, 1)).days
L.append(f"the 2026 compensation as a rate: {COMP/1.555/(days/365):.1%} a year on COP 1.555 tn over {days} days, against a 1y TES zero of about {avg_rate(date(2026,4,1), date(2026,11,20)):.1%}: the one time it was paid, it was paid at about the Treasury's own rate")
txt = '\n'.join(L); print(txt)
open(os.path.join(HERE, '..', 'results', 'cost_of_delay.txt'), 'w').write(txt + '\n')
trm = float(list(csv.DictReader(open(os.path.join(D, 'trm_daily_banrep.csv'))))[-1]['cop_per_usd'])
extra = f"at the latest TRM in the data ({trm:,.0f}): ${(tot - COMP)*1e12/SHARES*20/trm:.2f} an ADS gross, ${(tot_x - COMP)*1e12/SHARES*20/trm:.2f} beyond a quarter; nominal pesos over five years, not compounded"
print(extra)
open(os.path.join(HERE, '..', 'results', 'cost_of_delay.txt'), 'a').write(extra + '\n')
