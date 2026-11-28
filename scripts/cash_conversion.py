# Why I value Ecopetrol on dividends, not earnings: how much of profit was left after keeping the business running, 2023-25.
# Capex above depreciation is the spend that keeps production from falling. Consolidated, so it includes ISA.
from common import rows
R = rows('cash_flows_2023_2025.csv')
s = lambda k: sum(float(r[k]) for r in R)/1000
capex = s('capex_ppe') + s('capex_natural_resources') + s('capex_intangibles')
print(f"2023-25: capex COP {capex:.1f} tn, DD&A {s('dda'):.1f} tn, capex over DD&A {capex - s('dda'):.1f} tn")
print(f"net income to Ecopetrol shareholders {s('ni_attrib'):.1f} tn; capex over DD&A is {(capex - s('dda'))/s('ni_attrib'):.0%} of it")
print(f"  if 13% of capex and DD&A belong to ISA's minority holders (ISA is ~27% of 2026 capex, minorities own ~49% of it): {(capex - s('dda'))*0.87/s('ni_attrib'):.0%}")
# I don't print a free cash flow figure here: over 2023-25 the FEPC moved through both cash collections and
# COP 28.9 tn of non-cash dividend offsets, so any FCF number for the window needs a judgement about which side to count.
