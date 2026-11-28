# Everything the Colombian state and Ecopetrol owe each other, in one place, per ADS at today's peso.
# Also the only market price I have for a state IOU to Ecopetrol: January's sale of VAT refund rights.
from common import facts, rows, trm_on
F = facts(); sh = F['shares_outstanding']; ads = F['shares_per_ads']; fx = trm_on('2026-11-28'); px = F['ec_ads_close_2026_11_27']
L = {r['item']: float(r['cop_bn']) for r in rows('state_ledger.csv')}
per_ads = lambda bn: bn * 1e9 / sh * ads / fx
mcap_cop = sh / ads * px * fx / 1e9
owed_to = L['fepc_receivable'] + L['vat_refund_receivable']
dian = L['dian_vat_assessments_reficar'] + L['dian_vat_assessments_ecopetrol'] + L['dian_interest']
print(f"market cap at ${px} and TRM {fx:,.2f}: COP {mcap_cop/1000:.1f} tn")
print(f"state owes Ecopetrol: FEPC {L['fepc_receivable']/1000:.1f} tn (Sep) + VAT refunds {L['vat_refund_receivable']/1000:.2f} tn (Jun) = {owed_to/1000:.1f} tn, ${per_ads(owed_to):.2f}/ADS, {owed_to/mcap_cop:.0%} of market cap")
print(f"DIAN claims, not provisioned: {L['dian_vat_assessments_reficar']/1000:.1f} + {L['dian_vat_assessments_ecopetrol']/1000:.1f} + interest {L['dian_interest']/1000:.1f} = {dian/1000:.1f} tn, ${per_ads(dian):.2f}/ADS, {dian/mcap_cop:.0%} of market cap")
print(f"both ways: {(owed_to+dian)/1000:.1f} tn, {(owed_to+dian)/mcap_cop:.0%} of market cap")
s, c = L['vat_sold_receivable_reduction'], L['vat_sold_cash_received']
print(f"January VAT refund sale: {s/1000:.1f} tn of claims for {c/1000:.1f} tn cash = {c/s:.1%} of face, cost {L['vat_sold_cost']/1000:.1f} tn ({(s-c)/s:.1%} haircut)")
for name, bal in (('FEPC', L['fepc_receivable']), ('FEPC + VAT refunds', owed_to)):
    print(f"  {name} marked at that price: haircut {bal*(s-c)/s/1000:.2f} tn = ${per_ads(bal*(s-c)/s):.2f}/ADS")
vat_cash = L['vat_paid_on_fuel_imports_1q26'] + L['vat_paid_on_fuel_imports_2q26']
print(f"VAT paid in cash on fuel imports: 2025 {L['vat_paid_on_fuel_imports_2025']/1000:.1f} tn, H1 2026 {vat_cash/1000:.2f} tn")
print("DIAN claim, expected cost per ADS at a given chance Ecopetrol loses:")
for p in (0.0, 0.35, 0.5, 1.0):
    print(f"  {p:.0%}: ${per_ads(dian)*p:.2f}")
