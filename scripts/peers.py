# Forward P/E on Seeking Alpha consensus, same day, three Latin American state-linked oil companies.
from common import rows
for r in rows('peers.csv'):
    p = float(r['price'])
    print(f"{r['ticker']}: " + ", ".join(f"{y} {p/float(r['eps_'+y]):.1f}x" for y in ('2026','2027','2028')))
ec = {r['ticker']: r for r in rows('peers.csv')}
for t in ('PBR','YPF'):
    pe27 = float(ec[t]['price'])/float(ec[t]['eps_2027'])
    print(f"EC at {t}'s 2027 multiple ({pe27:.2f}x on EC's $1.82): ${pe27*1.82:.2f}")
