# Do yield buyers hold EC up into a big dividend? Every March since 2022, plus the June 2022 special.
# Anchors for each event: close before the proposal, two days after it, the meeting, the day before
# the ex-date, the ex-date, and 20 trading days after. Unadjusted Seeking Alpha closes for the ADR,
# the Brent fund (BNO), the LatAm 40 ETF (ILF) and Petrobras (PBR).
# 'Run-up' is from two days after the proposal to the day before the ex-date, so the dividend
# hasn't come off the price yet. 'After' is from the ex-date to 20 trading days later.
import os, csv

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'dividend_event_prices.csv'))))

def px(r, t): return [float(x) for x in r[t].split('/')]
L = []
L.append("event                                   proposal 2d   run-up to ex (EC / vs ILF / vs BNO)   ex-day drop vs dividend   20 days after ex (EC / vs ILF)")
runups, afters, drops = [], [], []
for r in rows:
    ec, bno, ilf = px(r, 'ec'), px(r, 'bno'), px(r, 'ilf')
    dv = float(r['dividend_per_ads'])
    prop = ec[1]/ec[0] - 1
    run = ec[3]/ec[1] - 1; run_i = run - (ilf[3]/ilf[1] - 1); run_b = run - (bno[3]/bno[1] - 1)
    exd = ec[4] - ec[3]
    aft = ec[5]/ec[4] - 1; aft_i = aft - (ilf[5]/ilf[4] - 1)
    big = 'no extraordinary' not in r['event']
    if big:
        runups.append(run_i); afters.append(aft_i); drops.append(-exd/dv)
    L.append(f"{r['event']:<40} {prop:+6.1%}       {run:+6.1%} / {run_i:+6.1%} / {run_b:+6.1%}            {exd:+.2f} vs {dv:.2f} ({-exd/dv:.0%})        {aft:+6.1%} / {aft_i:+6.1%}")
n = len(runups)
L.append('')
L.append(f"events with an extraordinary dividend: {n}. Run-up vs ILF positive in {sum(x > 0 for x in runups)} of {n}, average {sum(runups)/n:+.1%}. "
         f"After the ex-date vs ILF negative in {sum(x < 0 for x in afters)} of {n}, average {sum(afters)/n:+.1%}. Ex-day drop averages {sum(drops)/n:.0%} of the dividend.")
txt = '\n'.join(L)
print(txt)
open(os.path.join(HERE, '..', 'results', 'dividend_event_study.txt'), 'w').write(txt + '\n')
