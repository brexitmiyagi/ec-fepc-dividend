# Where the equity sits against the debt: Ecopetrol's own new bond, the Republic's own dollar bonds,
# a CAPM with Damodaran's Colombia premium, and what the interest-free FEPC loan is worth at TES yields.
from common import facts, rows, trm_on
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']; fx = trm_on('2026-11-28')
R = {r['item']: r['value'] for r in rows('rates_and_risk.csv')}
f = lambda k: float(R[k])
rep34 = f('republic_2032_yield') + (f('republic_2037_yield') - f('republic_2032_yield')) * 2 / 5   # straight line, 2032 to 2037
print(f"Republic of Colombia dollar yield for 2034, interpolated from October's 2032 and 2037 Yankees: {rep34:.2f}%")
print(f"Ecopetrol 2034 notes: {f('ecopetrol_2034_ytm'):.2f}%, spread to the Republic about {(f('ecopetrol_2034_ytm')-rep34)*100:.0f} bp")
print(f"CAPM, beta 1: UST 7y {f('ust_7y')}% + Damodaran Colombia ERP {f('damodaran_colombia_erp')}% = {f('ust_7y')+f('damodaran_colombia_erp'):.2f}%;"
      f" on the CDS-based ERP {f('damodaran_colombia_erp_cds')}% = {f('ust_7y')+f('damodaran_colombia_erp_cds'):.2f}%")
bal = [float(r['fepc_receivable_cop_tn']) for r in rows('fepc_receivable.csv')][-1]
for lab, y in (('TES 10y', f('tes_10y')), ("Ecopetrol's 2034 dollar notes", f('ecopetrol_2034_ytm'))):
    c = bal * y / 100
    print(f"FEPC COP {bal} tn interest-free, priced at {lab} {y}%: COP {c:.2f} tn a year = ${c*1e12/sh*ads/fx:.2f} per ADS")
S = {r['line']: float(r['cop_bn_per_usd1_brent_2027']) for r in rows('carf_brent_sensitivity_2027.csv')}
print(f"CARF, +$1 Brent in 2027: revenue +{S['total_revenue']:.0f} bn (dividends +{S['ecopetrol_dividends']:.0f}, tax +{S['tax_revenue']:.0f}), FEPC +{S['fepc_spending']:.0f} bn, net +{S['primary_balance']:.0f} bn;"
      f" FEPC eats {S['fepc_spending']/S['total_revenue']:.0%} of the gain and {S['fepc_spending']/S['ecopetrol_dividends']:.2f}x the extra dividend")
