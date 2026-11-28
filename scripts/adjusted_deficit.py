# Central government deficit adjusted for the fuel subsidy's timing.
# The GNC records the FEPC only when the Nation pays (MFMP 2024 footnote 90); in 2026 it recorded
# COP 3.2 tn of payments for the 2025 deficit even though they were made in TES (CARF, MFMP 2026 document).
# So the economic cost each year is the GNC balance plus the change in what the fund owes Ecopetrol.
# Ecopetrol's share only (Ecopetrol consolidated includes the Cartagena refinery); other importers are left out.
gnc = {2022: -5.3, 2023: -4.3, 2024: -6.7, 2025: -6.4, 2026: -5.3}          # 2026 is the MFMP 2026 figure; CARF says -7.4
gdp = {2022: 1584.562/1.077, 2023: 1587.2, 2024: 1713.316, 2025: 1853.945, 2026: 2009.0}   # 2022 from DANE 2023p national accounts bulletin (2023 1,584.6 tn, +7.7% nominal); 2023-25 DANE; 2026 implied by CARF
owed = {2021: 7.8, 2022: 26.3, 2023: 20.5, 2024: 7.6, 2025: 3.0, 2026: 13.1}
print("year  headline GNC  change in FEPC owed  adjusted")
rows = []
for y in range(2022, 2027):
    d = (owed[y] - owed[y-1]) / gdp[y] * 100
    adj = gnc[y] - d
    rows.append((y, gnc[y], -d, adj))
    print(f"{y}  {gnc[y]:+.1f}%        {-d:+.2f}pp            {adj:+.1f}%" + (f"  (CARF headline -7.4% -> adjusted {-7.4 - d:+.1f}%)" if y == 2026 else ""))
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, '..', 'results', 'adjusted_deficit.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['year', 'gnc_headline_pct', 'fepc_timing_pp', 'adjusted_pct']); w.writerows([(a, b, round(c, 2), round(e, 2)) for a, b, c, e in rows])
