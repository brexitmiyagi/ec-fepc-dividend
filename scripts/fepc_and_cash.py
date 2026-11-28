# How much of 2026's profit is a receivable from the Treasury, and how did the cash actually move.
from common import facts, rows
F = facts()
print('FEPC receivable owed to Ecopetrol by the Treasury, COP trillion:')
for r in rows('fepc_receivable.csv'):
    print(f"  {r['date']}: {float(r['fepc_receivable_cop_tn']):5.1f}")
fl = {r['item']: float(r['cop_tn']) for r in rows('fepc_flows_2026.csv')}
h1_accrual = fl['balance_2026_06_30'] - fl['balance_2025_12_31'] + fl['paid_in_TES_june_2026']
nine_m_accrual = h1_accrual + fl['accrual_3Q26']
paid = fl['paid_in_TES_june_2026'] + fl['paid_in_TES_sept_2026']
print(f"H1 2026 accrual (8.0 - 3.0 + 1.02 paid in TES): {h1_accrual:.2f}")
print(f"9M 2026 accrual: {nine_m_accrual:.2f}; paid back in 9M: {paid:.2f} ({fl['paid_in_TES_june_2026']:.2f} in TES in June, {fl['paid_in_TES_sept_2026']:.3f} in TES in September, zero in cash)")
print(f"check: 3.0 + {nine_m_accrual:.2f} - {paid:.2f} = {fl['balance_2025_12_31']+nine_m_accrual-paid:.2f} vs reported 11.4")
q = {r['quarter']: r for r in rows('ecopetrol_2026_quarters.csv')}
ni9 = float(q['9M26']['net_income_attrib_cop_bn'])/1000
print(f"9M 2026 net income to Ecopetrol shareholders: {ni9:.2f}; FEPC accrual is {nine_m_accrual/ni9:.0%} of it (accrual is pre-tax revenue, so this is a size comparison, not a share of profit)")
e3, e3p = float(q['3Q26']['ebitda_cop_bn']), float(q['3Q25']['ebitda_cop_bn'])
c3, c3p = float(q['3Q26']['operating_cash_flow_cop_bn']), float(q['3Q25']['operating_cash_flow_cop_bn'])
print(f"3Q26 vs 3Q25: EBITDA {e3p:,.0f} -> {e3:,.0f} ({e3/e3p-1:+.1%}); operating cash flow {c3p:,.0f} -> {c3:,.0f} ({c3/c3p-1:+.1%}); Q3 FEPC accrual {fl['accrual_3Q26']*1000:,.0f}")
print(f"cash the other way in H1 2026: dividends paid to the Nation COP {F['dividends_paid_to_nation_h1_2026']:,.0f} bn, to minorities COP {F['dividends_paid_to_minorities_h1_2026']:,.0f} bn")
print(f"so in 9M 2026 Ecopetrol paid the Nation {F['dividends_paid_to_nation_h1_2026']/1000:.2f} tn in cash dividends and got no FEPC cash, only {paid:.2f} tn of TES, while the IOU grew {11.4-3.0:.1f} tn")
tax9 = 9.87; pbt_rate = 0.373   # 9M 2026 income tax charge and effective rate, 3Q26 results
print(f"after tax at the 9M effective rate of {pbt_rate:.1%}, the FEPC accrual is worth about {nine_m_accrual*(1-pbt_rate):.1f} tn of net income, {nine_m_accrual*(1-pbt_rate)/ni9:.0%} of it")
