# Sum of the parts on an enterprise-value basis, to check the P/E version in model2.py.
# Segment 2027E EBITDA from model2.py; peer forward EV/EBITDA from Seeking Alpha (27-28 Nov 2026).
# ISA from its own 30 Sep 2026 consolidated statements.
SH, ADS, S0 = 41116694690, 20, 3498.46
per = lambda tn: tn*1e12/SH*ADS/S0
ebitda = {'E&P': 27.4, 'Refining': 9.5, 'Pipelines': 10.4}
oil_mult = (2.43 + 2.35) / 2          # Petrobras, YPF
pipe_mult = 4.32                      # TGS, Argentine regulated gas pipelines
isa_debt, isa_cash, isa_own_nci, isa_owners_eq = 1.538547+33.366724, 3.666526, 11.191797, 17.222058
isa_net_debt = isa_debt - isa_cash
isa_mcap, stake = 28.58, 0.514
ev_ex = ebitda['E&P']*oil_mult + ebitda['Refining']*oil_mult + ebitda['Pipelines']*pipe_mult
net_debt_ex = 101.3 - isa_net_debt     # Ecopetrol's end-2026E net debt less ISA's own; the ISA purchase debt stays with Ecopetrol
nci_book = 24.586 + 3.8                # H1-26 NCI + 49% of Brava at cost
isa_related_nci = isa_own_nci + (1-stake)*isa_owners_eq   # ISA's own minorities + 48.6% of ISA at book (before purchase accounting)
other_nci = nci_book - isa_related_nci
eq = ev_ex - net_debt_ex - other_nci + isa_mcap*stake
print(f"ISA net debt {isa_net_debt:.1f} tn (own statements); ISA EV {isa_mcap + isa_net_debt + isa_own_nci:.1f} tn")
print(f"ex-ISA EV {ev_ex:.1f} - ex-ISA net debt {net_debt_ex:.1f} - other minorities {other_nci:.1f} + 51.4% of ISA at market {isa_mcap*stake:.1f}")
print(f"equity {eq:.1f} tn = ${per(eq):.2f}/ADS, after DIAN ${per(eq)-0.65:.2f}")
for o in (other_nci - 4, other_nci + 4):
    e = ev_ex - net_debt_ex - o + isa_mcap*stake
    print(f"  if other minorities are {o:.1f} (purchase accounting shifts the ISA share): ${per(e)-0.65:.2f} after DIAN")
print("P/E basis (model2.py): $11.54 after DIAN.")
