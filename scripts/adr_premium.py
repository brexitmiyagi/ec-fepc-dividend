# ADR premium over the Bogota shares, weekly, last 12 months.
# premium = ADR close x TRM (in force on the ADR date) / 20 shares / local close - 1.
# Weekly closes can sit a day apart, and ex-dividend dates differ between the two lines,
# so single weeks are noisy. The average and how often it is positive are the point.
import csv, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
trm = {r['date']: float(r['cop_per_usd']) for r in csv.DictReader(open(os.path.join(DATA, 'trm_daily_banrep.csv')))}
def trm_on(d):
    ks = sorted(k for k in trm if k <= d); return trm[ks[-1]]
rows = list(csv.DictReader(open(os.path.join(DATA, 'adr_vs_local_weekly.csv'))))
prem = []
out = open(os.path.join(HERE, '..', 'results', 'adr_premium_weekly.csv'), 'w', newline='')
w = csv.writer(out); w.writerow(['adr_date', 'adr', 'trm', 'local', 'premium'])
for r in rows:
    fx = trm_on(r['adr_date']); p = float(r['ec_adr_close_usd'])*fx/20/float(r['ecopetrol_local_close_cop']) - 1
    prem.append((r['adr_date'], p)); w.writerow([r['adr_date'], r['ec_adr_close_usd'], fx, r['ecopetrol_local_close_cop'], round(p, 4)])
out.close()
v = [p for _, p in prem]
print(f"weeks {len(v)}: mean premium {st.mean(v):+.1%}, median {st.median(v):+.1%}, positive in {sum(p>0 for p in v)} of {len(v)}")
for half, sl in (('Dec 25 to May 26', [p for d, p in prem if d < '2026-06-01']), ('Jun to Nov 26', [p for d, p in prem if d >= '2026-06-01'])):
    print(f"  {half}: mean {st.mean(sl):+.1%}")
print("last 6 weeks: " + ", ".join(f"{d} {p:+.1%}" for d, p in prem[-6:]))
