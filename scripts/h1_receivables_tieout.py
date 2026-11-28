# The H1 2026 commentary says receivables rose COP 13.3 trillion "due to FEPC accruals". My balance roll
# gives an accrual of about 6 trillion. This ties both to the H1 2026 interim statements (6-K exhibit 99.1,
# filed 9 Nov 2026): cash-flow line "Trade and other receivables" and the FEPC movement in note 7, COP bn.
CF_H1_2026, CF_H1_2025 = -8_636, 4_687          # negative = receivables went up, a use of cash
NOTE7 = {'opening': 3_029, 'revenue': 5_999, 'mobilizations': 58, 'collections': -1_024,
         'opportunity cost adjustment': 45, 'dividend offset': -128}
CLOSING = 7_979
L = []
import os
HERE = os.path.dirname(os.path.abspath(__file__))
swing = CF_H1_2025 - CF_H1_2026
assert abs(swing - 13_323) < 1, swing
assert sum(NOTE7.values()) == CLOSING, sum(NOTE7.values())
roll = CLOSING - NOTE7['opening'] - NOTE7['collections'] - NOTE7['dividend offset']
L.append(f"cash-flow swing H1 2025 -> H1 2026: {swing:,} bn = the 13.3 tn in the commentary")
L.append(f"note 7: opening {NOTE7['opening']:,} + revenue {NOTE7['revenue']:,} + other {NOTE7['mobilizations'] + NOTE7['opportunity cost adjustment']:,} - collections {-NOTE7['collections']:,} - dividend offset {-NOTE7['dividend offset']:,} = closing {CLOSING:,}")
L.append(f"balance roll (closing - opening + collections + offset): {roll:,} bn vs note 7 revenue {NOTE7['revenue']:,} bn (difference is mobilizations and the opportunity cost line)")
L.append("no tax offsets of the fund in the half: none in note 7's movement")
txt = '\n'.join(L); print(txt)
open(os.path.join(HERE, '..', 'results', 'h1_receivables_tieout.txt'), 'w').write(txt + '\n')
