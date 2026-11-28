# My profit path per ADS against Seeking Alpha's consensus EPS. Same year-average peso for 2026, today's peso after.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import facts, rows, trm_avg, trm_on
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']
mine = {'2026': (18.47, trm_avg('2026-01-01', '2026-12-31')), '2027': (14.0, trm_on('2026-11-28')), '2028': (10.1, trm_on('2026-11-28'))}
for r in rows('consensus_eps.csv'):
    tn, fx = mine[r['year']]
    m = tn*1e12/sh*ads/fx
    print(f"{r['year']}: mine ${m:.2f} per ADS (COP {tn} tn at TRM {fx:,.0f}) vs consensus ${float(r['eps_usd_per_ads']):.2f} ({r['analysts']} analysts)")
