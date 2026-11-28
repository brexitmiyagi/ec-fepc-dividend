# Who decides the March dividend, what the reserve really is, and what happens
# when the Nation is owed a lot by Ecopetrol at dividend time.
#
# The occasional reserve is not a pot that sits there. Every March the meeting
# releases the old one and votes a new one (2026: released 17.1 tn incl. the
# fiscal reserve, re-formed 20.7 tn). The Nation holds 88.49% and cast 90.9% of
# the shares present in March 2026, which clears the 78% supermajority in
# Commercial Code art. 155. So the payout is the Nation's choice, inside the
# distributable pot.
#
# Then I line up the dividend against the fund receivable at the prior year-end.
# In 2022, 2023 and 2024, when Ecopetrol was owed a lot, the meeting added an
# extraordinary dividend and the Nation's share was netted against the fund.
# In 2025 and 2026, with small balances, there was no extraordinary dividend.
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
OUT = os.path.join(HERE, '..', 'results')

SHARES = 41_116_694_690          # 2025 20-F
NATION = 36_384_788_417          # 2025 20-F
CAPITAL = 25_040                 # subscribed and paid-in capital, COP bn (2025 20-F note 24.1)
RES_2025 = {'legal': 13_148, 'fiscal': 509, 'occasional': 16_635}   # COP bn at 31 Dec 2025 (20-F note 24.3)

# March 2026 distribution (minutes, Acta 050, 27 Mar 2026), COP
NI_2025_SEPARATE = 9_028_764_859_338
RELEASED = 17_144_573_697_440
POT = 25_664_256_953_415
RESERVE_PROPOSED = 21_141_420_537_494
RESERVE_VOTED = 20_689_136_895_901      # 2025 20-F 6.1, after the Ministry's counter-proposal
VOTE = {'company 110': 8.72404226, 'Ministry 121': 90.91514288, 'shareholder 130': 0.29664358}

# dividend history: year paid, DPS, extraordinary part, receivable at prior year-end, Nation share netted (COP bn)
HIST = [
    (2022, 448, 205, 7.8, None),   # 37 extraordinary in March, 168 from the reserve in June
    (2023, 593, 106, 26.3, 21576),
    (2024, 312, 34, 20.5, 7352),
    (2025, 214, 0, 7.6, 0),
    (2026, 121, 0, 3.0, 128),
]

ECP_SHARE_OF_RECEIVABLE = 0.79   # Q2 2026 call: 79% Ecopetrol S.A., 21% Reficar
YE26 = (13.1, 14.2)              # my index, spot and lagged, after the 15 Dec TES payment
BUDGET_DPS = 231                 # PGN 2027 annex / CARF: COP 8.39 tn to the Nation

L = []
res_total = sum(RES_2025.values())
L.append(f"reserves 31 Dec 2025: COP {res_total/1000:.1f} tn vs subscribed capital {CAPITAL/1000:.1f} tn -> reserves exceed capital: {res_total > CAPITAL}")
L.append("  so art. 454 lifts the legal minimum payout from 50% to 70% unless 78% of shares present vote otherwise")
L.append(f"March 2026: separate net income {NI_2025_SEPARATE/1e12:.2f} tn + released reserves {RELEASED/1e12:.2f} tn -> pot {POT/1e12:.2f} tn")
div_voted = POT - RESERVE_VOTED
L.append(f"  company proposal: dividend {(POT-RESERVE_PROPOSED)/1e12:.3f} tn (COP 110), reserve {RESERVE_PROPOSED/1e12:.2f} tn")
L.append(f"  Ministry's version: dividend {div_voted/1e12:.3f} tn (COP {div_voted/SHARES:.0f}/share, {div_voted/NI_2025_SEPARATE*100:.1f}% payout), reserve {RESERVE_VOTED/1e12:.2f} tn")
L.append(f"  the extra dividend came straight out of the reserve: {(RESERVE_PROPOSED-RESERVE_VOTED)/1e9:.0f} bn less reserve = {(div_voted-(POT-RESERVE_PROPOSED))/1e9:.0f} bn more dividend")
L.append("  votes, % of shares present: " + ', '.join(f"{k} {v:.2f}%" for k, v in VOTE.items()))
L.append(f"  occasional reserve now: COP {RESERVE_VOTED/SHARES:.0f} a share")
L.append('')
L.append("year paid  DPS  extra  receivable at prior YE (tn)  Nation share netted (tn)")
for y, dps, ex, rec, net in HIST:
    L.append(f"{y}      {dps:>4}  {ex:>4}   {rec:>5.1f}                        {'n/a' if net is None else f'{net/1000:.2f}'}")
L.append('')
for ye in YE26:
    ecp = ye * ECP_SHARE_OF_RECEIVABLE
    dps = ecp * 1e12 / NATION
    L.append(f"YE26 receivable {ye:.1f} tn -> Ecopetrol S.A. share {ecp:.1f} tn -> dividend that nets it all against the Nation: COP {dps:.0f}/share ({dps/BUDGET_DPS*100-100:+.0f}% vs the budget's {BUDGET_DPS}); minorities' cash cost {dps*(SHARES-NATION)/1e12:.2f} tn")

# Book versus market for a minority holder. Netting cancels the Treasury's IOU at face, but the
# market (and my valuation) takes the receivable at face less a year at the 12.25% policy rate.
# Compare the budget (COP 231 in cash to everyone, the receivable collected later) with full netting.
PV = 1/1.1225
FWD_COP_PER_USD = 231*20/1.27      # the peso the note uses for March 2027 (COP 231 = $1.27 an ADS)
MIN = SHARES - NATION
L.append('')
for ye in YE26:
    rec = ye*1e12
    dps = ye*ECP_SHARE_OF_RECEIVABLE*1e12/NATION
    # budget: cash out 231 a share; receivable worth PV x face
    eq_a = -BUDGET_DPS*SHARES + PV*rec
    # netting: Nation's dividend offsets the receivable at face, minorities paid cash
    eq_b = -dps*MIN + PV*(rec - dps*NATION)
    gain = (dps - BUDGET_DPS) + (eq_b - eq_a)/SHARES
    L.append(f"book vs market, YE26 {ye:.1f} tn: full netting at COP {dps:.0f} vs budget {BUDGET_DPS}: minority gain COP {gain:.1f}/share = ${gain*20/FWD_COP_PER_USD:.2f} an ADS (at book it is zero)")

txt = '\n'.join(L)
print(txt)
open(os.path.join(OUT, 'reserve_and_netting.txt'), 'w').write(txt + '\n')
