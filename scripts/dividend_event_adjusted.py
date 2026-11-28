# The event study again, on abnormal returns. For each event I fitted EC's daily log returns on the
# LatAm 40 ETF (ILF) and the Brent fund (BNO) over the 250 trading days ending 10 days before the
# board's proposal (fewer for 2022, where my price data starts in November 2021), then summed EC's
# return minus the fitted return. Run-up: two days after the proposal to the day before the ex-date.
# Post: the 20 trading days after the ex-date (the ex-day itself left out). The fit was run on Seeking
# Alpha daily closes; the parameters and sums are in data/dividend_event_abnormal_returns.csv.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'dividend_event_abnormal_returns.csv'))))
L = ["event        extraordinary   run-up abnormal (t)   post-ex abnormal (t)"]
for r in rows:
    L.append(f"{r['event']:<12} {r['extraordinary']:<15} {float(r['runup_car_pct']):+6.1f}% ({float(r['runup_t']):+.2f})      {float(r['post_car_pct']):+6.1f}% ({float(r['post_t']):+.2f})")
ex = [r for r in rows if r['extraordinary'] == 'yes']
up = [float(r['runup_car_pct']) for r in ex]; post = [float(r['post_car_pct']) for r in ex]
L.append('')
L.append(f"extraordinary events: run-up positive in {sum(u > 0 for u in up)} of {len(ex)} (the miss is June 2022, the runoff); post-ex negative in {sum(p < 0 for p in post)} of {len(ex)}, but only 2022's two are more than a point; average post-ex {sum(post)/len(post):+.1f}%")
L.append("four events: a pattern worth trading around, not a law")
txt = '\n'.join(L); print(txt)
open(os.path.join(HERE, '..', 'results', 'dividend_event_adjusted.txt'), 'w').write(txt + '\n')
