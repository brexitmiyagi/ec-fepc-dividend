# The precedent: when the Treasury owed Ecopetrol a lot, the Nation took its dividend as a cancellation of that debt.
from common import facts, rows
F = facts(); sh = F['shares_outstanding']
# payouts on local (Colombian IFRS) profit, which is what the dividend is voted on
local = {r['year']: float(r['ni_attrib_local_cop_bn']) for r in rows('local_net_income.csv')}
fepc = {r['date'][:4]: float(r['fepc_receivable_cop_tn']) for r in rows('fepc_receivable.csv')}
print('year paid | FEPC owed at prior year-end (tn) | dividend per share | payout of prior-year profit | Nation dividend offset vs FEPC (tn)')
for r in rows('dividends_and_offsets.csv'):
    y = r['year_paid']; ey = r['earnings_year']
    ni = local[ey]
    if r['dps_cop']:
        dps = float(r['dps_cop']); total = dps * sh / 1e9
    else:
        total = float(r['dividends_paid_cop_bn']); dps = total * 1e9 / sh
    off = float(r['nation_offset_vs_fepc_cop_bn'])/1000 if r['nation_offset_vs_fepc_cop_bn'] else None
    offs = f"{off:5.2f}" if off is not None else '  n/a'
    print(f"  {y} | {fepc.get(ey, float('nan')):5.1f} | COP {dps:4.0f} | {total/ni:5.0%} | {offs}")
print('2022: COP 168 of the 448 was an extraordinary dividend out of the occasional reserve, requested by the Ministry of Finance as part of settling the FEPC')
print('2023: COP 106 of the 593 was extraordinary; COP 21,576 bn of the Nation\'s dividend was netted against the FEPC, which is', f"{21576/24323:.0%}", 'of everything paid')
print('2026: the board proposed COP 110 (50.1% of 2025 local profit of COP 9,029 bn) on 4 Mar 2026; the meeting on 27 Mar voted COP 121 (55.1%)')
