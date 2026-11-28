# What the FEPC receivable costs Ecopetrol to carry. It earns no interest, and the marginal dollar Ecopetrol
# borrows costs what the 2034 notes priced at. Peso cost of funding differs; this is the dollar-bond yardstick.
from common import facts, trm_on, rows
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']; fx = trm_on('2026-11-28')
bal = [float(r['fepc_receivable_cop_tn']) for r in rows('fepc_receivable.csv')][-1]
y = F['bond_2034_ytm']/100
cost = bal*y
print(f"FEPC receivable COP {bal} tn x {y:.2%} = COP {cost:.2f} tn a year = ${cost*1e12/sh*ads/fx:.2f} per ADS")
for hi in (12.7, 18.2):
    print(f"  at the year-end range top/bottom COP {hi} tn: ${hi*y*1e12/sh*ads/fx:.2f} per ADS a year")
