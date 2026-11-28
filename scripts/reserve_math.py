# What the occasional reserve is worth per ADS, and what it would cost Ecopetrol in cash to pay it out if the Nation nets its share against the FEPC.
from common import facts, trm_on
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']; px = F['ec_ads_close_2026_11_27']
fx = trm_on('2026-11-28')
res = F['occasional_reserve_mar_2026']
per_sh = res / sh; per_ads_usd = per_sh * ads / fx
print(f"occasional reserve set on 27 Mar 2026: COP {res/1e12:.2f} tn = COP {per_sh:.0f} a share = US${per_ads_usd:.2f} an ADS at TRM {fx:,.2f} ({per_ads_usd/px:.0%} of the ${px} close)")
print(f"if all of it were paid out and the Nation netted its {F['nation_stake']:.2%} against the FEPC: Nation share COP {res*F['nation_stake']/1e12:.1f} tn (no cash leaves), minorities COP {res*(1-F['nation_stake'])/1e12:.2f} tn in cash")
print(f"the Nation alone clears the 78% supermajority needed to approve a dividend: it holds {F['nation_stake']:.2%}")
