# What the credit market thinks. Colombia sold dollar bonds on 26 October 2026 and Ecopetrol sold an
# 8-year on 9 November. Ecopetrol's term sheet gives the yield but not the spread, so I take it over the
# 7-year Treasury par yield that day (its benchmark is the October 2033 note). The Nation's spread at
# Ecopetrol's maturity is interpolated between its 2032 and 2037 bonds on years to maturity.
# Two weeks apart, new-issue levels, not secondary trading; TRACE trade data would firm this up.
import os, csv
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
b = {r['security']: r for r in csv.DictReader(open(os.path.join(D, 'credit_new_issues_2026.csv'))) if True}
ust = {r['date']: r for r in csv.DictReader(open(os.path.join(D, 'ust_par_2026_selected.csv')))}
yrs = lambda r: (date.fromisoformat(r['maturity']) - date.fromisoformat(r['pricing_date'])).days/365.25
c32, c37, ec = b['7.000% 2032'], b['7.625% 2037'], b['7.875% 2034']
t_ec = yrs(ec)
w = (t_ec - yrs(c32))/(yrs(c37) - yrs(c32))
nation_at_ec = float(c32['spread_bp']) + w*(float(c37['spread_bp']) - float(c32['spread_bp']))
ec_spread = (float(ec['yield_to_maturity']) - float(ust['2026-11-09']['ust_7y']))*100
L = [f"Colombia, 26 Oct: 2032 at {c32['spread_bp']} bp, 2037 at {c37['spread_bp']} bp over Treasuries",
     f"Nation interpolated to Ecopetrol's {t_ec:.1f} years: {nation_at_ec:.0f} bp",
     f"Ecopetrol 2034, 9 Nov: yield {ec['yield_to_maturity']}% less 7-year Treasury {ust['2026-11-09']['ust_7y']}% = {ec_spread:.0f} bp",
     f"Ecopetrol over the Nation: about {ec_spread - nation_at_ec:.0f} bp; book US$ {int(ec['book_usd_m']):,} m for US$ {int(ec['size_usd_m']):,} m ({int(ec['book_usd_m'])/int(ec['size_usd_m']):.1f}x)",
     "reading: credit prices Ecopetrol as a near-sovereign and isn't worried about the fund. Netting moves no cash: it is a transfer between the Nation and minority shareholders, and bondholders rank ahead of both. The equity problem is the multiple, not solvency."]
txt = '\n'.join(L); print(txt)
open(os.path.join(HERE, '..', 'results', 'credit_check.txt'), 'w').write(txt + '\n')
