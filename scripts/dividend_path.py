# The dividend the price is anchored on, and what follows it. Per ADS at today's peso.
from common import facts, trm_on
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']; fx = trm_on('2026-11-28'); px = F['ec_ads_close_2026_11_27']
to = lambda tn: tn*1e12/sh*ads/fx
path = [('2026 (paid, on 2025 profit)', F['ec_dividend_2026_per_ads']), ('2027 (60% of 2026 profit, COP 18.47 tn)', to(0.60*18.47)),
        ('2028 (55% of 2027 strip profit, COP 14.0 tn)', to(0.55*14.0)), ('2029 on (55% of mid-cycle COP 12.16 tn)', to(0.55*12.16))]
for lab, d in path: print(f"{lab}: ${d:.2f}, {d/px:.1%} on ${px}")
print(f"trailing yield {F['ec_dividend_yield_ttm']}%, 5-year average yield {F['ec_dividend_yield_5y_avg']}% (Seeking Alpha)")
