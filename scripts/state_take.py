# What Colombia takes from each Ecopetrol barrel: dividends, taxes and royalties (company totals),
# against the fuel fund the Treasury owes back. First pass, 2021-2026. 2015-2020 and the
# split by royalties and taxes for each year need the annual sustainability reports (Spanish), not done yet.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
trm = {}
for r in csv.DictReader(open(os.path.join(D, 'trm_monthly_2005_2026.csv'))): trm.setdefault(r['month'][:4], []).append(float(r['trm_avg']))
out = []
for r in csv.DictReader(open(os.path.join(D, 'state_take.csv'))):
    y = r['year']; fx = sum(trm[y])/len(trm[y])
    if not r['transfers_to_nation_cop_tn'] or not r['production_kboed']:
        print(f"{y}: transfers {r['transfers_to_nation_cop_tn'] or 'n/a'}; Nation dividend COP {r['nation_dividend_received_cop_bn'] or 'n/a'} bn"); continue
    t = float(r['transfers_to_nation_cop_tn']); bbl = float(r['production_kboed'])*1e3*365
    usd = t*1e12/fx/bbl
    print(f"{y}: COP {t} tn to the Nation = ${usd:.1f} a barrel produced, Brent ${float(r['brent_avg']):.1f} ({usd/float(r['brent_avg']):.0%} of Brent); FEPC owed at year-end COP {r['fepc_receivable_ye_cop_tn']} tn")
    out.append((y, round(usd, 1), r['brent_avg']))
with open(os.path.join(HERE, '..', 'results', 'state_take_per_barrel.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['year', 'usd_per_boe_to_nation', 'brent']); w.writerows(out)
