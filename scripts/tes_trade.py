# The TES 2s15s steepener, done properly.
# Curve: Banco de la Republica's zero-coupon TES curve (Nelson-Siegel), which it publishes at 1, 5 and 10 years.
# Three points pin a Nelson-Siegel curve exactly once the decay is fixed, so I refit each month-end and read
# off 2 and 15 years. 15 years is past the last published point, so I show three decay values to see how much
# that extrapolation matters. Second source for the level: Investing.com par yields on 27 Nov 2026.
# Carry is funded at the BanRep policy rate (12.25%, held at the October 2026 board meeting).
# Durations treat each leg as a zero (T/(1+y)). Benchmark coupon bonds have shorter durations, so the dealer's
# DV01 ratio will differ; the point here is the size and sign, not a ticket.
import csv, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'banrep_tes_zero_monthly_2010_2026.csv'))))
def load(t, l):
    x = l*t; f1 = (1 - math.exp(-x))/x
    return [1.0, f1, f1 - math.exp(-x)]
def solve(A, b):
    M = [r[:] + [b[i]] for i, r in enumerate(A)]
    for i in range(3):
        p = max(range(i, 3), key=lambda k: abs(M[k][i])); M[i], M[p] = M[p], M[i]
        for k in range(i+1, 3):
            f = M[k][i]/M[i][i]
            for j in range(i, 4): M[k][j] -= f*M[i][j]
    x = [0, 0, 0]
    for i in (2, 1, 0):
        x[i] = (M[i][3] - sum(M[i][j]*x[j] for j in range(i+1, 3)))/M[i][i]
    return x
def curve(r, l):
    b = solve([load(1, l), load(5, l), load(10, l)], [float(r['zero_1y']), float(r['zero_5y']), float(r['zero_10y'])])
    return lambda t: sum(bi*li for bi, li in zip(b, load(t, l)))
POLICY = 12.25
ENTRY_PAR = (12.313, 13.322)   # Investing.com 2Y and 15Y, 27 Nov 2026
# The trade as called on 27 Nov is on Investing.com par yields: entry 101bp, target 160, stop 60 (+59/-41).
# On BanRep's zero curve the same distances from its 76bp are 135 and 35.
TARGET, STOP = 135, 35
out = []
for l in (0.4, 0.6, 0.8):
    s = [(r['date'], (curve(r, l)(15) - curve(r, l)(2))*100) for r in rows]
    now = s[-1][1]; hist = sorted(v for _, v in s)
    pct = lambda v: sum(1 for h in hist if h <= v)/len(hist)
    z = curve(rows[-1], l)
    print(f"decay {l}: {rows[-1]['date']} zero 2Y {z(2):.2f}%, 15Y {z(15):.2f}%, 2s15s {now:.0f}bp; "
          f"percentile since 2010 (monthly) {pct(now):.0%}; median {hist[len(hist)//2]:.0f}bp, 10th {hist[len(hist)//10]:.0f}, 90th {hist[9*len(hist)//10]:.0f}; "
          f"zero-curve target {TARGET} sits at {pct(TARGET):.0%}, stop {STOP} at {pct(STOP):.0%}")
    out.append((l, s))
l, s = out[1]
z = curve(rows[-1], l)
d2, d15 = 2/(1 + z(2)/100), 15/(1 + z(15)/100)
carry = 1e4*((z(2) - POLICY)/100/d2 - (z(15) - POLICY)/100/d15)   # bp of spread a year, per unit DV01
roll = (z(2) - z(1.75))*100 - (z(15) - z(14.75))*100            # bp over three months
print(f"\nzero-curve carry {carry:+.1f}bp a year ({carry/4:+.1f}bp a quarter), roll-down {roll:+.1f}bp a quarter")
# Same carry with coupon-bond durations (par bonds at the Investing yields)
def par_dur(y, n):
    y /= 100; return (1 - (1 + y)**-n)/y   # modified duration of a par bond with annual coupons
pd2, pd15 = par_dur(ENTRY_PAR[0], 2), par_dur(ENTRY_PAR[1], 15)
carry_par = 1e4*((ENTRY_PAR[0] - POLICY)/100/pd2 - (ENTRY_PAR[1] - POLICY)/100/pd15)
print(f"par-bond carry (Investing yields, durations {pd2:.2f} and {pd15:.2f}) {carry_par:+.1f}bp a year ({carry_par/4:+.1f}bp a quarter)")
print(f"Investing.com par 2s15s on 27 Nov: {(ENTRY_PAR[1]-ENTRY_PAR[0])*100:.0f}bp; BanRep zero 2s15s on 20 Nov: {s[-1][1]:.0f}bp (different date and par vs zero)")
dv01 = 10e6   # COP 10 million a basis point on each leg
print(f"DV01-neutral at COP 10m/bp a leg: buy about COP {dv01/(d2*1e-4)/1e9:.0f}bn of 2Y, sell about COP {dv01/(d15*1e-4)/1e9:.1f}bn of 15Y (zero durations {d2:.2f}, {d15:.2f}); "
      f"with par durations COP {dv01/(pd2*1e-4)/1e9:.0f}bn and {dv01/(pd15*1e-4)/1e9:.1f}bn")
ch = [s[i][1] - s[i-3][1] for i in range(3, len(s))]
sd = (sum(c*c for c in ch)/len(ch))**0.5
print(f"three-month change in 2s15s since 2010: s.d. {sd:.0f}bp. Target is +{TARGET - s[-1][1]:.0f}bp ({(TARGET - s[-1][1])/sd:.1f} s.d.), stop -{s[-1][1] - STOP:.0f}bp ({(s[-1][1]-STOP)/sd:.1f} s.d.)")
with open(os.path.join(HERE, '..', 'results', 'tes_2s15s_monthly.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['date', 'zero_2s15s_bp'])
    for d, v in s: w.writerow([d, round(v, 1)])
