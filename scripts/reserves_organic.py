# What the capex above depreciation bought. Reserve replacement with the royalty reclassification
# and purchases taken out. From 2026 some royalties are paid in cash instead of barrels, so those
# barrels now count as Ecopetrol's reserves, with a cash royalty against them. Nothing new was found.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'reserves_2021_2025.csv'))))
tot_add = tot_prod = 0
for r in R:
    if not r['royalty_reclass_mmboe']: continue
    add, prod = float(r['additions_mmboe']), float(r['production_mmboe'])
    org = add - float(r['royalty_reclass_mmboe']) - float(r['purchases_mmboe']) + float(r['sales_mmboe'])
    tot_add += org; tot_prod += prod
    print(f"{r['year']}: reported RRR {r['rrr_reported_pct']}%, organic (ex royalty reclass and M&A) {org/prod:.0%}  [{org:.1f} of {prod:.1f} mmboe]")
print(f"2023-2025 organic replacement {tot_add/tot_prod:.0%} (company three-year average 91%)")
res = 1944 - 95.8 - 4.5 - 14.4
print(f"end-2025 reserves without the royalty reclassifications {res:.0f} mmboe = {res/248.0:.1f} years at 2025 output (company 7.8)")
print(f"if organic replacement stays at {tot_add/tot_prod:.0%}, reserves shrink {(1-tot_add/tot_prod)*248/res:.1%} a year")
