# Does EC move when the Treasury publishes its Ecopetrol dividend line? Close the day before
# to two trading days after, against the iShares Latin America 40 ETF (ILF) and Petrobras (PBR).
# Seeking Alpha daily closes. Four events; this is a look, not a test.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
for r in csv.DictReader(open(os.path.join(HERE, '..', 'data', 'event_study_prices.csv'))):
    ec = float(r['ec_after'])/float(r['ec_before'])-1; ilf = float(r['ilf_after'])/float(r['ilf_before'])-1; pbr = float(r['pbr_after'])/float(r['pbr_before'])-1
    print(f"{r['date']} {r['event'][:55]:55s} EC {ec:+.1%} | vs LatAm ETF {ec-ilf:+.1%} | vs Petrobras {ec-pbr:+.1%}")
