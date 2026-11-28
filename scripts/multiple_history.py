# Has Ecopetrol always traded at a premium to Petrobras? Trailing EV/EBITDA at each year-end, 2016-2024,
# from the 20-F XBRL: EV = market value of the ADRs' underlying shares + borrowings (+ Petrobras leases
# from 2019, when IFRS 16 put them on the balance sheet) - cash + minorities; EBITDA = operating profit
# + depreciation and amortisation. Ecopetrol is in pesos (market value at the year-end TRM), Petrobras
# in dollars. Ecopetrol consolidates ISA from August 2021, which lifts its multiple: ISA is a regulated
# utility that trades much higher. Today's point uses Seeking Alpha's trailing EV/EBITDA on the same
# all-in basis (EC 4.08, PBR 3.06, 28 Nov 2026).
import os, csv

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'ec_pbr_multiple_history_inputs.csv'))))
EC_SH, PBR_ON, PBR_PN = 41_116_694_690, 7_442_231_382, 13_044_496_930 - 7_442_231_382
f = lambda r, k: float(r[k])
L = ["year   EC EV/EBITDA   PBR EV/EBITDA   EC / PBR"]
ratios = {}
for r in rows:
    mcap_ec = f(r, 'ec_adr_close')*EC_SH/20*f(r, 'trm')/1e9
    ev_ec = mcap_ec + f(r, 'ec_borrowings_cop_bn') - f(r, 'ec_cash_cop_bn') + f(r, 'ec_nci_cop_bn')
    m_ec = ev_ec/(f(r, 'ec_op_profit_cop_bn') + f(r, 'ec_da_cop_bn'))
    mcap_pb = (f(r, 'pbr_adr_close')*PBR_ON + f(r, 'pbra_adr_close')*PBR_PN)/2/1e9
    ev_pb = mcap_pb + f(r, 'pbr_borrowings_usd_bn') + f(r, 'pbr_leases_usd_bn') - f(r, 'pbr_cash_usd_bn') + f(r, 'pbr_nci_usd_bn')
    m_pb = ev_pb/(f(r, 'pbr_op_profit_usd_bn') + f(r, 'pbr_da_usd_bn'))
    ratios[r['year']] = m_ec/m_pb
    L.append(f"{r['year']}   {m_ec:5.2f}          {m_pb:5.2f}           {m_ec/m_pb:4.2f}{'   (ISA consolidated)' if int(r['year']) >= 2021 else ''}")
pre = [v for y, v in ratios.items() if int(y) <= 2020]
post = [v for y, v in ratios.items() if int(y) >= 2021]
today = 4.08/3.06
L.append('')
L.append(f"EC/PBR ratio: 2016-2020 average {sum(pre)/len(pre):.2f} (range {min(pre):.2f}-{max(pre):.2f}); 2021-2024 with ISA average {sum(post)/len(post):.2f} (range {min(post):.2f}-{max(post):.2f}); today on Seeking Alpha's trailing basis {today:.2f}")
L.append(f"forward, oil business only: EC implied 2.94x vs PBR 2.43x = {2.94/2.43:.2f}")
peers = {r['ticker']: float(r['ev_ebitda_fy1']) for r in csv.DictReader(open(os.path.join(HERE, '..', 'data', 'peer_multiples_2026_11_28.csv')))}
latam = sorted([peers['PBR'], peers['YPF']]); europe = sorted([peers[t] for t in ('SHEL', 'TTE', 'BP', 'E')])
med = lambda x: (x[len(x)//2] + x[(len(x) - 1)//2])/2
L.append(f"groups (forward): state-controlled, sub-investment-grade sovereign (PBR, YPF) median {med(latam):.2f}; European majors (Shell, Total, BP, Eni) median {med(europe):.2f}; Equinor {peers['EQNR']} sits apart (Norway's special petroleum tax). Seven companies is too few for a regression with three or four drivers, so I use the groups and Ecopetrol's own history.")
L.append(f"fair oil multiple from history: Petrobras {peers['PBR']} x 2016-2020 average ratio {sum(pre)/len(pre):.2f} = {peers['PBR']*sum(pre)/len(pre):.2f}x; at the top of that range ({max(pre):.2f}) {peers['PBR']*max(pre):.2f}x")
txt = '\n'.join(L)
print(txt)
open(os.path.join(HERE, '..', 'results', 'multiple_history.txt'), 'w').write(txt + '\n')
