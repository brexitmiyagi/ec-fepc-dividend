# A forecast for the March 2027 dividend, as a distribution, from three pieces:
# 1) 2026 profit to shareholders: anywhere between Q4 = Q3 again (COP 18.47 tn) and Q4 = Q2 again
#    (COP 19.81 tn), uniform (dividend_scenarios.py).
# 2) the ordinary payout: drawn with equal weight from the five ordinary payouts since 2022 (on profit
#    to shareholders as restated) and the one the Treasury's 2027 budget implies (COP 231 a share).
# 3) netting: with my 65% odds the Nation nets part of its dividend against the fund receivable. If it
#    does, it nets either all of Ecopetrol S.A.'s share (2023) or two-thirds of what it was owed (2024),
#    50/50, and the dividend rises if the ordinary payout isn't enough to cover that.
# Ecopetrol S.A.'s share of the receivable at year-end: 79% of COP 13.1-14.2 tn, uniform.
# The weights in 2) and 3) are my judgement and are printed so anyone can change them.
import os, csv, random
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
SHARES, NATION = 41_116_694_690, 36_384_788_417
ORD_DPS = {2022: 243, 2023: 487, 2024: 278, 2025: 214, 2026: 121}
ni = {int(r['year_paid']): float(r['net_income_attrib_prior_year_cop_bn']) for r in csv.DictReader(open(os.path.join(D, 'dividends_and_offsets.csv')))}
payouts = [ORD_DPS[y]*SHARES/1e9/ni[y] for y in ORD_DPS]
BUDGET = 231; NI_LO, NI_HI = 18.47, 19.81
payouts.append(BUDGET*SHARES/1e12/((NI_LO + NI_HI)/2))
P_NET, NET_FRAC = 0.65, (1.0, 2/3)
random.seed(2027)
N = 200_000
draws = []
for _ in range(N):
    ni26 = random.uniform(NI_LO, NI_HI)*1e12
    dps = random.choice(payouts)*ni26/SHARES
    if random.random() < P_NET:
        rec = random.uniform(13.1, 14.2)*0.79*1e12
        dps = max(dps, random.choice(NET_FRAC)*rec/NATION)
    draws.append(dps)
draws.sort()
q = lambda p: draws[int(p*N)]
mean = sum(draws)/N
L = ["ordinary payouts used (share of profit to shareholders): " + ', '.join(f"{y} {p:.0%}" for y, p in zip(list(ORD_DPS) + ['budget'], payouts))]
L.append(f"netting odds {P_NET:.0%}; if netted, share of what's owed: all (2023) or two-thirds (2024), 50/50")
L.append('')
hi = [d for d in draws if d >= 280]; lo = [d for d in draws if d < 280]
L.append(f"the distribution has two humps, so I don't give a single number (the mean, COP {mean:.0f}, sits where almost nothing lands):")
L.append(f"  high: a payout like 2022, 2023 or 2025 (about 64%), or a top-up to net Ecopetrol S.A.'s whole share; both land here: {len(hi)/N:.0%}, COP {hi[len(hi)//10]:.0f} to {hi[9*len(hi)//10]:.0f} (10th-90th)")
L.append(f"  low: a payout like 2024, 2026 or the budget's (47-54%) and no top-up: {len(lo)/N:.0%}, COP {lo[len(lo)//10]:.0f} to {lo[9*len(lo)//10]:.0f} (10th-90th)")
L.append(f"  share of outcomes between COP 265 and 285: {sum(265 <= d < 285 for d in draws)/N:.0%}")
L.append(f"10th-90th percentile: COP {q(0.1):.0f} to {q(0.9):.0f}; 25th-75th: COP {q(0.25):.0f} to {q(0.75):.0f}")
for lvl in (200, 231, 260, 284, 308):
    L.append(f"P(dividend > COP {lvl}) = {sum(d > lvl for d in draws)/N:.0%}")
L.append('')
L.append("without netting the payout alone puts the dividend at: " + ', '.join(f"COP {p*(NI_LO + NI_HI)/2*1e12/SHARES:.0f}" for p in payouts))
txt = '\n'.join(L); print(txt)
open(os.path.join(HERE, '..', 'results', 'dps_forecast.txt'), 'w').write(txt + '\n')

# robustness: only this government's last two ordinary votes (2025, 2026) and the budget
def run(pays, p_net=P_NET, seed=2027):
    random.seed(seed); out = []
    for _ in range(N):
        ni26 = random.uniform(NI_LO, NI_HI)*1e12
        dps = random.choice(pays)*ni26/SHARES
        if random.random() < p_net:
            dps = max(dps, random.choice(NET_FRAC)*random.uniform(13.1, 14.2)*0.79*1e12/NATION)
        out.append(dps)
    out.sort(); return out
R = ['', 'robustness']
for label, pays, pn in (("this government's 2025 and 2026 votes plus the budget", payouts[3:], P_NET),
                        ("all payouts, netting odds 50%", payouts, 0.50),
                        ("all payouts, netting odds 80%", payouts, 0.80)):
    d = run(pays, pn)
    R.append(f"  {label}: median COP {d[N//2]:.0f}, mean {sum(d)/N:.0f}, 10-90% {d[N//10]:.0f}-{d[9*N//10]:.0f}, P(>231) {sum(x > 231 for x in d)/N:.0%}")
txt2 = '\n'.join(R); print(txt2)
open(os.path.join(HERE, '..', 'results', 'dps_forecast.txt'), 'a').write(txt2 + '\n')
