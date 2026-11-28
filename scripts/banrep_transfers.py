# The central bank's profit to the Treasury, three ways: what BanRep approved, what the 2027 budget
# annex's fiscal table books (SPNF note), and what the annex's budget-execution text says came in as
# capital revenue. The fiscal table matches BanRep to within COP 3 bn every year. The execution text
# doesn't: 2024 shows 1.6 tn against 9.2 approved, because most of 2023's profit came as TES out of
# BanRep's own portfolio (Law 2342 of 2023), which cancels debt rather than landing as revenue.
# 2025 shows 9.2 against 10.0. I can't place that 0.8 tn without the Treasury's execution report.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'banrep_transfers.csv'))))
L = ["received  approved  fiscal table  gap   budget execution text  gap    paid in"]
for r in rows:
    a = float(r['approved_transfer_cop_bn']); t = float(r['fiscal_table_cop_bn'])
    e = float(r['budget_execution_text_cop_bn']) if r['budget_execution_text_cop_bn'] else None
    L.append(f"{r['year_received']}      {a:7,.0f}   {t:7,.0f}     {t - a:+4,.0f}   " + (f"{e:7,.0f}               {e - a:+6,.0f}" if e else "    n/a                  n/a ") + f"   {r['paid_in']}")
L.append('')
L.append("2024's gap is most likely the TES part of the payment (I haven't seen the split). 2025's 0.8 tn is unexplained: the fiscal table has the full 10.03 tn, so the money is in the fiscal accounts; the budget text's 9.2 is on a narrower basis. Not material to Ecopetrol.")
txt = '\n'.join(L); print(txt)
open(os.path.join(HERE, '..', 'results', 'banrep_transfers.txt'), 'w').write(txt + '\n')
