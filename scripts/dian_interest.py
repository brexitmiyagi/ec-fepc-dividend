# How fast the DIAN claim grows while the suits run.
# Interest on the assessment was COP 4.9 tn in the 2025 20-F (31 Dec 2025) and about COP 5.6 tn at June 2026.
# Late-payment interest on taxes is the usury rate less 2 points (Art. 635 of the tax statute):
# 27.24% a year in September 2026 and 26.59% in October (Superfinanciera usury rate, Resolution 1472).
assessed, i0, i1, months = 7.8, 4.9, 5.6, 6
growth = (i1 - i0) / (months/12)
print(f"interest grew COP {i1-i0:.1f} tn in {months} months = COP {growth:.1f} tn a year")
for rate in (0.2724, 0.2659):
    print(f"at {rate:.2%} simple interest that is the rate on about COP {growth/rate:.1f} tn of tax (assessment incl. penalties {assessed})")
SH, ADS, S0 = 41116694690, 20, 3498.46
per_ads = growth*1e12/SH*ADS/S0
print(f"claim grows about ${per_ads:.2f} an ADS a year; at a 35% chance of losing, the expected cost rises ${0.35*per_ads:.2f} an ADS a year")
total_jun = assessed + i1
for yrs in (1, 2, 3):
    t = total_jun + growth*yrs
    print(f"  claim in {yrs} year(s) from June 2026: COP {t:.1f} tn = ${t*1e12/SH*ADS/S0:.2f} an ADS")
