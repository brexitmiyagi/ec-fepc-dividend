# Who burns the subsidised diesel, and what the targeted reform implies.
#
# What is already outside the fund (documented):
# - Large consumers buying 10,000+ barrels a month negotiate at market, at least export parity
#   (Ley 681 de 2001), and power generators in the interconnected system count as large
#   consumers whatever they burn (Decree 1073 of 2015, art. 2.2.1.1.2.2.1.4, as quoted in the
#   MHCP-MME technical concept of Nov 2023).
# - Since Decree 0763 of 18 Jun 2024 the rest of the large consumers (20,000+ gallons a month)
#   pay at least import parity, so their fuel "will not be stabilized or subsidized by the FEPC"
#   (Ecopetrol 2025 20-F). Exceptions kept on the fund: generators in the non-interconnected
#   zones and mass transit.
# So El Nino diesel for thermal plants in the grid should not add to the fund. It shows up as
# full-price sales for the refiner instead.
#
# What I can't get: SICOM doesn't publish retail diesel by type of user. So I turn the
# government's own estimate for ending the subsidy on private and official vehicles
# (COP 0.698 tn a year) into the share of diesel it assumes those vehicles burn.
import os, io, contextlib, runpy

HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HERE, 'december_scenarios.py'))
par_d, dsl_ip = g['par_d'], g['dsl_ip']

H1_DIESEL_MGAL = 961.14       # SICOM, first half 2026
FOSSIL = 0.90
TARGETED = 0.698              # COP tn a year, government estimate
LARGE_CONSUMER_SHARE = 0.05   # of ACPM, Minister Bonilla, June 2024 (press)

annual_fossil_gal = H1_DIESEL_MGAL * 2 * FOSSIL * 1e6
gap = par_d - dsl_ip
L = []
L.append(f"fossil diesel sold through the fund: about {annual_fossil_gal/1e6:,.0f} million gallons a year (SICOM H1 2026 x2 x {FOSSIL:.0%})")
L.append(f"2027 gap at the strip: parity COP {par_d:,.0f} - producer income {dsl_ip:,.0f} = {gap:,.0f} a gallon")
L.append(f"whole diesel subsidy at that gap: COP {annual_fossil_gal*gap/1e12:.1f} tn a year")
for label, gp in [('2027 strip gap', gap), ('October 2026 gap per Lumen (COP 7,800)', 7800)]:
    gal = TARGETED * 1e12 / gp
    L.append(f"targeted reform COP {TARGETED} tn at the {label}: {gal/1e6:,.0f} million gallons = {gal/annual_fossil_gal*100:.1f}% of fund diesel")
L.append(f"large consumers already outside since Aug 2024: about {LARGE_CONSUMER_SHARE:.0%} of ACPM (press, June 2024)")
txt = '\n'.join(L)
print(txt)
open(os.path.join(HERE, '..', 'results', 'diesel_users.txt'), 'w').write(txt + '\n')
