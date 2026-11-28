# How EC traded the change of government, against Brent (BNO) and the LatAm 40 ETF (ILF).
# Dates are the ones the press reports: first round 31 May 2026 (Sunday), runoff 21 Jun (Sunday),
# inauguration 7 Aug, Ecopetrol board elected 15 Sep, exploration and fracking announced at the new
# president's swearing-in in Santa Marta on 26 Sep (Saturday), asset-sale report 25 Nov.
# ILF drops 11% between 23 and 26 Oct, which looks like a distribution, so no window spans that day.
import csv, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'ec_ilf_bno_daily_2026.csv'))))
D = [r['date'] for r in R]; EC = [float(r['ec_close']) for r in R]; IL = [float(r['ilf_close']) for r in R]; BN = [float(r['bno_close']) for r in R]
def at(d):   # last trading day on or before d
    return max(i for i, x in enumerate(D) if x <= d)
def after(d):  # first trading day on or after d
    return min(i for i, x in enumerate(D) if x >= d)
# EC's daily beta to Brent, May-Oct, to strip oil out of the political windows
ret = lambda a, i: a[i]/a[i-1]-1
idx = [i for i in range(1, len(D)) if D[i] < '2026-10-23']
x = [ret(BN, i) for i in idx]; y = [ret(EC, i) for i in idx]
mx, my = sum(x)/len(x), sum(y)/len(y)
beta = sum((a-mx)*(b-my) for a, b in zip(x, y))/sum((a-mx)**2 for a in x)
print(f"EC daily beta to BNO, May-Oct 2026: {beta:.2f}")
ev = [("First round (31 May)", '2026-05-29', '2026-05-31'),
      ("Runoff (21 Jun)", '2026-06-18', '2026-06-21'),
      ("Inauguration (7 Aug)", '2026-08-06', '2026-08-07'),
      ("Board elected (15 Sep)", '2026-09-14', '2026-09-15'),
      ("Exploration and fracking (26 Sep)", '2026-09-25', '2026-09-26'),
      ("Asset-sale report (25 Nov)", '2026-11-24', '2026-11-25')]
print("event: EC, ILF, BNO, EC less ILF, EC less beta x Brent (one trading day)")
out = []
for name, pre, day in ev:
    i0, i1 = at(pre), after(day)
    e, l, b = EC[i1]/EC[i0]-1, IL[i1]/IL[i0]-1, BN[i1]/BN[i0]-1
    out.append((name, e, l, b))
    print(f"  {name:34s} {D[i0]}->{D[i1]}  EC {e:+.1%}  ILF {l:+.1%}  BNO {b:+.1%}  vs ILF {e-l:+.1%}  vs oil {e-beta*b:+.1%}")
def span(a, b):
    i0, i1 = at(a), at(b)
    return EC[i1]/EC[i0]-1, BN[i1]/BN[i0]-1, IL[i1]/IL[i0]-1
for a, b, lab in (('2026-05-29', '2026-09-15', 'pre-election to the September high'), ('2026-09-15', '2026-11-27', 'September high to now'),
                  ('2026-10-30', '2026-11-27', 'since 30 October'), ('2026-05-29', '2026-11-27', 'pre-election to now')):
    e, bn, il = span(a, b)
    print(f"{lab:36s}: EC {e:+.1%}, Brent ETF {bn:+.1%}, ILF {il:+.1%}" + ("" if b > '2026-10-23' and a < '2026-10-23' else "") )
print(f"EC high {max(EC):.2f} on {D[EC.index(max(EC))]}; now {EC[-1]:.2f} ({EC[-1]/max(EC)-1:+.1%}); pre-first-round close {EC[at('2026-05-29')]:.2f}")
