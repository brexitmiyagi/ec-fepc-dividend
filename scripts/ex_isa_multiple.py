# Is Ecopetrol expensive only because it consolidates ISA? Take ISA out at its own market value,
# using ISA's 30 Sep 2026 statements for its debt, cash and its own minority holders.
SH, ADS, PX, S0 = 41116694690, 20, 13.48, 3498.46
mcap = PX/ADS*S0*SH/1e12
net_debt, nci_book = 101.3, 24.586 + 3.8
ebitda27, isa_ebitda27 = 56.8, 9.4
isa_debt, isa_cash, isa_own_nci, isa_owners_eq = 1.538547+33.366724, 3.666526, 11.191797, 17.222058
isa_mcap, stake = 28.58, 0.514
ev = mcap + net_debt + nci_book
isa_ev = isa_mcap + (isa_debt - isa_cash) + isa_own_nci
isa_related_nci = isa_own_nci + (1-stake)*isa_owners_eq
ev_ex = (mcap - stake*isa_mcap) + (net_debt - (isa_debt - isa_cash)) + (nci_book - isa_related_nci)
print(f"EC EV {ev:.1f} / 2027E EBITDA {ebitda27} = {ev/ebitda27:.2f}x")
print(f"ISA EV {isa_ev:.1f} (market cap + net debt {isa_debt-isa_cash:.1f} + own minorities {isa_own_nci:.1f}) / {isa_ebitda27} = {isa_ev/isa_ebitda27:.2f}x")
print(f"EC without ISA: EV {ev_ex:.1f} / EBITDA {ebitda27-isa_ebitda27:.1f} = {ev_ex/(ebitda27-isa_ebitda27):.2f}x")
print(f"on the consensus basis (x{4.23/(ev/ebitda27):.2f}): {ev_ex/(ebitda27-isa_ebitda27)*4.23/(ev/ebitda27):.1f}x vs Petrobras 2.43x, YPF 2.35x, Parex 2.46x")
print(f"ISA explains {((ev/ebitda27) - ev_ex/(ebitda27-isa_ebitda27))/((ev/ebitda27) - 2.43):.0%} of the premium to Petrobras on my numbers")
