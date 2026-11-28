# Builds ec_model.xlsx: the same driver model as model2.py, in formulas you can change.
# Blue cells are inputs. Everything else is a formula. Run recalc after building.
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "ec_model.xlsx")

wb = Workbook()
F = "Arial"
BLUE = Font(name=F, color="0000FF"); BLK = Font(name=F); GRN = Font(name=F, color="008000")
BOLD = Font(name=F, bold=True); HEAD = Font(name=F, bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="5B3A29"); YEL = PatternFill("solid", fgColor="FFFF00")
thin = Side(style="thin", color="BBBBBB")

def style_sheet(ws, widths):
    for col, w in widths.items(): ws.column_dimensions[col].width = w
    for row in ws.iter_rows():
        for c in row:
            if c.font is None or c.font.name != F:
                c.font = Font(name=F, bold=c.font.bold if c.font else False, color=c.font.color if c.font else None)

def header(ws, r, labels):
    for i, l in enumerate(labels):
        c = ws.cell(row=r, column=1+i, value=l); c.font = HEAD; c.fill = HFILL

# ---------------- Inputs ----------------
wi = wb.active; wi.title = "Inputs"
wi["A1"] = "Ecopetrol (EC) driver model, inputs"; wi["A1"].font = Font(name=F, bold=True, size=13)
wi["A2"] = "Blue = input you can change. Yellow = key assumption. Units: COP trillion unless stated. Prices as of 27-28 Nov 2026."
N = {}   # name -> absolute ref on Inputs
r = 4
def inp(name, label, val, fmt="0.00", note=None, key=False):
    global r
    wi.cell(row=r, column=1, value=label).font = BLK
    c = wi.cell(row=r, column=2, value=val); c.font = BLUE; c.number_format = fmt
    if key: c.fill = YEL
    if note: wi.cell(row=r, column=3, value=note).font = Font(name=F, italic=True, color="666666")
    N[name] = f"Inputs!$B${r}"; r += 1
def section(t):
    global r
    r += 1; wi.cell(row=r, column=1, value=t).font = BOLD; r += 1

section("Market")
inp("px", "EC ADS price, 27 Nov 2026 ($)", 13.48, "$0.00", "NYSE close")
inp("s0", "Peso spot (TRM), COP per USD", 3498.46, "#,##0.00", "Banco de la Republica TRM, 28 Nov 2026")
inp("tes", "TES 5-year yield", 0.1293, "0.00%", "Peso forward by covered interest parity")
inp("ust", "US Treasury 5-year yield", 0.0474, "0.00%", "27 Nov 2026")
inp("beta", "Peso elasticity to Brent (log)", -0.0157, "0.000", "Monthly 2021-2026 fit; 2005-2026 is -0.123", key=True)
inp("shares", "Shares outstanding", 41116694690, "#,##0")
inp("ads", "Shares per ADS", 20, "0")
section("Brent strip, CME settlements 25 Nov 2026 ($/bbl, annual average)")
for y, v in zip(range(2027, 2033), (83.5833, 73.8850, 71.0592, 69.4992, 68.1175, 66.7008)):
    inp(f"brent{y}", f"Brent {y}", v, "0.00", "CME Brent futures" if y == 2027 else None)
inp("shift", "Brent shift on whole strip ($/bbl)", 0, "0.0", "Scenario lever. Bear -15, Bull +15", key=True)
section("Refined product strip, CME 25 Nov 2026 ($/gal) and USGC basis ($/bbl)")
for y, ho, rb in ((2027, 3.3361, 2.4728), (2028, 2.7432, 2.2314), (2029, 2.5228, 2.1758)):
    inp(f"ho{y}", f"NY Harbor ULSD (HO) {y}", ho, "0.0000")
    inp(f"rb{y}", f"RBOB gasoline {y}", rb, "0.0000")
inp("basis_d", "USGC minus NYH diesel basis ($/bbl)", -4.2756, "0.00", "EIA spot, 2026 average")
inp("basis_g", "USGC minus NYH gasoline basis ($/bbl)", 1.785, "0.00", "EIA spot, 2026 average")
section("Exploration and production")
inp("prod27", "Net production 2027 (kboed)", 725, "0", "9M26 719.8; 2026 plan 730-740", key=True)
inp("decline", "Production decline per year after 2027", 0.01, "0.0%", key=True)
inp("diff27", "Crude basket minus Brent, 2027 ($/bbl)", -8.3, "0.0", "9M26 basket vs Brent")
inp("difflr", "Crude basket minus Brent, 2028 on ($/bbl)", -6.0, "0.0")
inp("a_ep", "E&P EBITDA per boe intercept (COP)", -103861.39, "#,##0", "Fitted on H1-25, Q3-25, Q4-25, H1-26, Q3-26")
inp("b_ep", "E&P EBITDA per boe slope (per COP of basket)", 0.769084, "0.0000")
inp("infl", "Colombian cost inflation", 0.045, "0.0%")
inp("tax", "Corporate tax rate", 0.35, "0.0%")
inp("epfix", "E&P D&A + finance + other, 2025 (COP tn)", 14.08, "0.00", "11.10 scales with barrels, rest with the peso")
section("Surtax (Art. 240 ET): Brent percentile thresholds, Oct-2026 dollars (p30 / p45 / p60)")
for y, th in zip(range(2027, 2033), ((78.46, 84.87, 88.72), (79.97, 86.32, 90.99), (79.38, 84.88, 88.83), (79.27, 84.93, 90.83), (83.54, 87.93, 91.95), (83.71, 88.21, 92.39))):
    inp(f"p30_{y}", f"{y} p30", th[0], "0.00"); inp(f"p45_{y}", f"{y} p45", th[1], "0.00"); inp(f"p60_{y}", f"{y} p60", th[2], "0.00")
section("Refining")
inp("a_rf", "Margin intercept ($/bbl)", -0.7288, "0.00", "Integrated margin vs USGC crack index, 4 quarters")
inp("b_rf", "Margin slope on crack index", 0.66627, "0.000")
inp("kbd", "Throughput (kbd)", 415, "0", "2026 plan 410-420")
inp("refcash", "Refining cash cost (COP/bbl)", 22750, "#,##0", "9M26")
inp("adj", "Calibration scale (Q3-26)", 0.88583, "0.000")
section("Pipelines and ISA")
inp("pipe_e", "Pipeline EBITDA at TRM 3,455 (COP tn)", 9.85, "0.00", "2026E; dollar tariffs")
inp("pipe_n", "Pipeline profit to shareholders at TRM 3,455", 3.921, "0.000")
inp("isa_e", "ISA EBITDA 2026 (COP tn)", 9.2, "0.00")
inp("isa_n", "ISA profit to Ecopetrol 2026", 0.687, "0.000")
section("2026 and cash")
inp("ni26", "2026E profit to shareholders, local basis", 19.227, "0.00", "9M actual 13.71 + Q4 model 5.52", key=True)
inp("payout27", "Payout voted March 2027", 0.493, "0.0%", "Treasury budget: COP 8,389 bn to the Nation in 2027 (MFMP 2026, PGN 2027 annex)", key=True)
inp("payout", "Payout from 2028", 0.55, "0%", "2025 profit payout 55.1%")
inp("nation", "Nation's stake", 0.8849, "0.00%")
inp("capex", "Capex per year", 25.0, "0.0", "2026 plan COP 22-27 tn")
inp("ncidiv", "Dividends to minorities in subsidiaries", 2.9, "0.0")
inp("nci", "Profit to minorities", 3.8, "0.0")
inp("da", "Depreciation and amortisation", 15.5, "0.0")
inp("cash", "Cash and equivalents", 16.3, "0.0")
inp("nd26", "Net debt end-2026E", 101.32, "0.00")
inp("fepc26", "FEPC receivable end-2026E", 13.1, "0.00", "11.4 at Sep + Q4 index 3.24 - 1.555 TES on 15 Dec", key=True)
inp("collect", "Treasury pays last year's FEPC during the year (1 yes, 0 no)", 1, "0", "Set 0 to test the 2.5x ceiling", key=True)
inp("fepcmid", "FEPC receivable end-2026E, midpoint of spot and lagged index", 13.65, "0.00", "13.1 spot, 14.2 lagged (fepc_index.py)", key=True)
inp("policy", "Policy rate, to discount the receivable one year", 0.1225, "0.00%", "BanRep policy rate; the receivable is collected during 2027")
inp("offset", "Nation nets its dividend against the FEPC (1 yes, 0 no)", 0, "0")
section("FEPC tracker calibration")
inp("kd", "ACPM producer income (COP/bbl)", 6296.22*42, "#,##0", "CREG Circular 358/360 de 2026: COP 6,296.22/gal from 1 Oct 2026")
inp("kg", "Gasoline producer income (COP/bbl)", 10790.85*42, "#,##0", "CREG Circular 360 de 2026: COP 10,790.85/gal from 2 Oct 2026")
inp("vd", "Diesel volume, fossil (kbd)", 113.79, "0.0", "SICOM H1-26 national sales 961.1m gal x 90% fossil")
inp("vg", "Gasoline volume, fossil (kbd)", 131.83, "0.0", "SICOM H1-26 national sales 1,113.5m gal x 90% fossil")
inp("adder", "Delivery cost over Gulf Coast spot (COP/bbl)", 28000, "#,##0", "Freight, insurance, port; fitted on Q1-Q3 2026", key=True)
section("Valuation")
inp("rf7", "US Treasury 7-year", 0.0482, "0.00%")
inp("crp", "Colombia equity premium (Damodaran)", 0.0708, "0.00%")
inp("g", "Dollar dividend growth after 2032", -0.02, "0.0%", "Organic reserve replacement 72% (2023-25) implies -3.8%/yr; half taken", key=True)
inp("pe", "Peer 2027 P/E (Petrobras, YPF average)", 4.665, "0.00x")
inp("pipeyrs", "Pipeline life (years, flat dollar profit)", 15, "0")
inp("isamc", "ISA market cap (COP tn)", 28.58, "0.00", "COP 25,800 close 27 Nov 2026")
inp("isastake", "Ecopetrol stake in ISA", 0.514, "0.0%")
inp("isadebt", "ISA acquisition debt (USD bn)", 3.64, "0.00")
inp("dian", "DIAN VAT claim incl. interest (COP tn)", 13.4, "0.0")
inp("pdian", "Probability Ecopetrol loses", 0.35, "0%", key=True)
inp("wcash", "Weight on cash value (rest on sum of the parts)", 0.5, "0%", key=True)
inp("hist", "Five-year average dividend yield", 0.1439, "0.00%")
style_sheet(wi, {"A": 58, "B": 16, "C": 60})

# ---------------- Model sheets (one per scenario) ----------------
YRS = list(range(2027, 2033))
COLS = ["B", "C", "D", "E", "F", "G"]
def model_sheet(name, shift_formula):
    ws = wb.create_sheet(name)
    ws["A1"] = f"{name}: 2027-2032 build"; ws["A1"].font = Font(name=F, bold=True, size=13)
    ws["A2"] = "Brent shift for this sheet ($/bbl)"; ws["B2"] = shift_formula; ws["B2"].font = GRN if "Inputs" in str(shift_formula) else BLUE
    header(ws, 4, ["COP tn unless stated"] + [str(y) for y in YRS])
    rows = {}
    labels = ["t (years from Nov-26)", "Brent ($/bbl)", "Peso forward x oil link", "Production (kboed)", "Basket minus Brent",
              "E&P EBITDA", "Surtax", "E&P profit", "Diesel crack ($/bbl)", "Gasoline crack ($/bbl)", "Crack index",
              "Refining margin ($/bbl)", "Refining EBITDA", "Refining profit", "Pipeline EBITDA", "Pipeline profit",
              "ISA EBITDA", "ISA profit", "EBITDA", "Profit to shareholders", "EPS ($/ADS)", "FEPC accrual"]
    for i, l in enumerate(labels):
        rows[l] = 5+i; ws.cell(row=5+i, column=1, value=l)
    R = lambda l, c: f"{c}{rows[l]}"
    for j, (y, c) in enumerate(zip(YRS, COLS)):
        prev = COLS[j-1] if j else None
        ws[R("t (years from Nov-26)", c)] = 0.59+j
        ws[R("Brent ($/bbl)", c)] = f"={N[f'brent{y}']}+$B$2"
        ws[R("Peso forward x oil link", c)] = f"={N['s0']}*((1+{N['tes']})/(1+{N['ust']}))^{c}5*EXP({N['beta']}*LN({c}6/{N[f'brent{y}']}))"
        ws[R("Production (kboed)", c)] = f"={N['prod27']}*(1-{N['decline']})^{j}"
        ws[R("Basket minus Brent", c)] = f"={N['diff27']}" if j == 0 else f"={N['difflr']}"
        ws[R("E&P EBITDA", c)] = (f"=365*{c}8*1000*({N['a_ep']}*(0.5*{c}7/3455.2+0.5*(1+{N['infl']})^{c}5)"
                                   f"+{N['b_ep']}*({c}6+{c}9)*{c}7)/10^12")
        ws[R("Surtax", c)] = (f"=IF({c}6<{N[f'p30_{y}']},0,IF({c}6<{N[f'p45_{y}']},0.05,IF({c}6<{N[f'p60_{y}']},0.1,0.15)))")
        ws[R("E&P profit", c)] = (f"=({c}10-(11.1*{c}8/720+({N['epfix']}-11.1)*{c}7/4052.3))*(1-{N['tax']}-{c}11)")
        if y <= 2029:
            ws[R("Diesel crack ($/bbl)", c)] = f"={N[f'ho{y}']}*42+{N['basis_d']}-{N[f'brent{y}']}"
            ws[R("Gasoline crack ($/bbl)", c)] = f"={N[f'rb{y}']}*42+{N['basis_g']}-{N[f'brent{y}']}"
        else:
            ws[R("Diesel crack ($/bbl)", c)] = f"={prev}13"
            ws[R("Gasoline crack ($/bbl)", c)] = f"={prev}14"
        ws[R("Crack index", c)] = f"=0.59*{c}13+0.41*{c}14"
        ws[R("Refining margin ($/bbl)", c)] = f"={N['a_rf']}+{N['b_rf']}*{c}15"
        ws[R("Refining EBITDA", c)] = f"=365*{N['kbd']}*1000*({c}16*{c}7-{N['refcash']}*(1+{N['infl']})^{c}5)/10^12*{N['adj']}"
        ws[R("Refining profit", c)] = f"=({c}17-2.087)*0.5594"
        ws[R("Pipeline EBITDA", c)] = f"={N['pipe_e']}*{c}7/3455.2"
        ws[R("Pipeline profit", c)] = f"={N['pipe_n']}*{c}7/3455.2"
        ws[R("ISA EBITDA", c)] = f"={N['isa_e']}*(1+{N['infl']})^{c}5"
        ws[R("ISA profit", c)] = f"={N['isa_n']}*(1+{N['infl']})^{c}5"
        ws[R("EBITDA", c)] = f"={c}10+{c}17+{c}19+{c}21"
        ws[R("Profit to shareholders", c)] = f"={c}12+{c}18+{c}20+{c}22"
        ws[R("EPS ($/ADS)", c)] = f"={c}24*10^12/{N['shares']}*{N['ads']}/{c}7"
        if y <= 2029:
            ws[R("FEPC accrual", c)] = (f"=MAX(0,365*1000*({N['vd']}*(({N[f'ho{y}']}*42+{N['basis_d']})*{c}7+{N['adder']}-{N['kd']})"
                                         f"+{N['vg']}*(({N[f'rb{y}']}*42+{N['basis_g']})*{c}7+{N['adder']}-{N['kg']}))/10^12)")
        else:
            ws[R("FEPC accrual", c)] = 0
    for rr in range(5, 27):
        for c in COLS:
            cell = ws[f"{c}{rr}"]; cell.font = BLK
            cell.number_format = {5: "0.00", 6: "0.0", 7: "#,##0", 8: "0", 9: "0.0", 11: "0%", 25: "$0.00", 15: "0.0", 16: "0.0", 13: "0.0", 14: "0.0"}.get(rr, "0.0")
    ws[f"A{rows['FEPC accrual']+2}"] = "FEPC accrual after 2029 set to zero: no product strip that far out. Pipeline profit flat in dollars: tariffs up about 3% a year, volumes down about 3%."
    style_sheet(ws, {"A": 34, **{c: 11 for c in COLS}})
    return ws

model_sheet("Base", f"={N['shift']}")
model_sheet("Bear", f"={N['shift']}-15")
model_sheet("Bull", f"={N['shift']}+15")

# ---------------- Cash bridge ----------------
wbr = wb.create_sheet("Bridge")
wbr["A1"] = "Sources and uses, 2027-2028 (Base sheet)"; wbr["A1"].font = Font(name=F, bold=True, size=13)
header(wbr, 3, ["COP tn", "2027", "2028"])
bl = ["Profit to shareholders", "Plus minorities and D&A", "Funds from operations", "FEPC accrued", "FEPC collected (incl. TES)",
      "Of which netted against the Nation's dividend", "Working capital from FEPC", "Operating cash flow", "Capex",
      "Dividends to subsidiary minorities", "Dividend declared (on prior-year profit)", "Of which to the Nation",
      "Ecopetrol dividend paid in cash", "Free cash flow after dividends", "FCF before Ecopetrol's dividend (FCFE)",
      "Net debt, year-end", "FEPC owed, year-end", "Gross debt / EBITDA", "Ceiling", "Headroom (x)"]
for i, l in enumerate(bl): wbr.cell(row=4+i, column=1, value=l)
for j, c in enumerate(("B", "C")):
    mc = "B" if j == 0 else "C"
    p = "B" if j == 0 else "B"
    wbr[f"{c}4"] = f"=Base!{mc}24"
    wbr[f"{c}5"] = f"={N['nci']}+{N['da']}"
    wbr[f"{c}6"] = f"={c}4+{c}5"
    wbr[f"{c}7"] = f"=Base!{mc}26"
    wbr[f"{c}8"] = f"={N['collect']}*{N['fepc26']}" if j == 0 else f"={N['collect']}*B7"
    wbr[f"{c}9"] = f"={N['offset']}*MIN({c}16,{c}8)"
    wbr[f"{c}10"] = f"=-({c}7-({c}8-{c}9))"
    wbr[f"{c}11"] = f"={c}6+{c}10"
    wbr[f"{c}12"] = f"=-{N['capex']}"
    wbr[f"{c}13"] = f"=-{N['ncidiv']}"
    wbr[f"{c}14"] = f"={N['payout27']}*{N['ni26']}" if j == 0 else f"={N['payout']}*Base!B24"
    wbr[f"{c}15"] = f"={c}14*{N['nation']}"
    wbr[f"{c}16"] = f"=-({c}14-{c}9)"
    wbr[f"{c}17"] = f"={c}11+{c}12+{c}13+{c}16"
    wbr[f"{c}18"] = f"={c}17-{c}16"
    wbr[f"{c}19"] = f"={N['nd26']}-{c}17" if j == 0 else f"=B19-{c}17"
    wbr[f"{c}20"] = f"={N['fepc26']}+{c}7-{c}8" if j == 0 else f"=B20+{c}7-{c}8"
    wbr[f"{c}21"] = f"=({c}19+{N['cash']})/Base!{mc}23"
    wbr[f"{c}22"] = 2.5
    wbr[f"{c}23"] = f"={c}22-{c}21"
# fix the offset cap: offset limited by Nation's share and by what is collected
for c in ("B", "C"):
    wbr[f"{c}9"] = f"={N['offset']}*MIN({c}15,{c}8)"
for rr in range(4, 24):
    for c in ("B", "C"):
        wbr[f"{c}{rr}"].number_format = "0.00x" if rr in (21, 22, 23) else "0.0;(0.0);-"
wbr["B22"].font = BLUE; wbr["C22"].font = BLUE
wbr["A25"] = "Toggle Inputs 'Treasury pays last year's FEPC' to 0 to see the ceiling test. An offset settles the receivable without cash, so it lowers cash in and cash out by the same amount."
style_sheet(wbr, {"A": 46, "B": 12, "C": 12})

# ---------------- Valuation ----------------
wv = wb.create_sheet("Valuation")
wv["A1"] = "Valuation and rating"; wv["A1"].font = Font(name=F, bold=True, size=13)
wv["A3"] = "Cost of equity, CAPM"; wv["B3"] = f"={N['rf7']}+{N['crp']}"; wv["B3"].number_format = "0.00%"
header(wv, 5, ["Dividend per ADS ($)", "2027", "2028", "2029", "2030", "2031", "2032"])
for k, sh in enumerate(("Base", "Bear", "Bull")):
    rr = 6+k
    wv.cell(row=rr, column=1, value=sh)
    wv[f"B{rr}"] = f"={N['payout27']}*{N['ni26']}*10^12/{N['shares']}*{N['ads']}/({N['s0']}*((1+{N['tes']})/(1+{N['ust']}))^0.45)"
    for j, c in enumerate(("C", "D", "E", "F", "G")):
        src = COLS[j]
        wv[f"{c}{rr}"] = (f"={N['payout']}*{sh}!{src}24*10^12/{N['shares']}*{N['ads']}/({sh}!{COLS[j+1]}7"
                          f"*((1+{N['tes']})/(1+{N['ust']}))^({0.45+j+1}-{0.59+j+1}))")
    for c in "BCDEFG": wv[f"{c}{rr}"].number_format = "$0.00"
header(wv, 10, ["Scenario", "Probability", "Value a year out ($/ADS)"])
for k, (sh, pr) in enumerate((("Base", 0.266), ("Bear", 0.396), ("Bull", 0.338))):
    rr = 11+k; src = 6+k
    wv.cell(row=rr, column=1, value=sh)
    wv[f"B{rr}"] = pr; wv[f"B{rr}"].font = BLUE; wv[f"B{rr}"].number_format = "0%"
    terms = "+".join(f"{c}{src}/(1+$B$3)^{(j+1)+0.45-1}" for j, c in enumerate("CDEFG"))
    wv[f"C{rr}"] = f"={terms}+G{src}*(1+{N['g']})/($B$3-{N['g']})/(1+$B$3)^{5+0.45-1}"
    wv[f"C{rr}"].number_format = "$0.00"
wv["A14"] = "Probability-weighted cash value"; wv["C14"] = "=SUMPRODUCT(B11:B13,C11:C13)"; wv["C14"].number_format = "$0.00"
wv["A15"] = "Probabilities sum to"; wv["C15"] = "=SUM(B11:B13)"; wv["C15"].number_format = "0%"

wv["A17"] = "Sum of the parts (2027E, Base)"; wv["A17"].font = BOLD
sot = [("E&P at peer P/E", f"=Base!B12*{N['pe']}"), ("Refining at peer P/E", f"=Base!B18*{N['pe']}"),
       ("Pipelines, flat dollar profit for N years", f"=Base!B20*(1-(1+$B$3)^-{N['pipeyrs']})/$B$3"),
       ("ISA stake at market", f"={N['isamc']}*{N['isastake']}"),
       ("Less ISA acquisition debt", f"=-{N['isadebt']}*{N['s0']}/1000")]
for i, (l, f) in enumerate(sot):
    rr = 18+i; wv.cell(row=rr, column=1, value=l); wv[f"B{rr}"] = f; wv[f"B{rr}"].number_format = "0.0"
    wv[f"C{rr}"] = f"=B{rr}*10^12/{N['shares']}*{N['ads']}/{N['s0']}"; wv[f"C{rr}"].number_format = "$0.00"
wv["A23"] = "Sum of the parts, net"; wv["B23"] = "=SUM(B18:B22)"; wv["C23"] = "=SUM(C18:C22)"
wv["B23"].number_format = "0.0"; wv["C23"].number_format = "$0.00"
wv["A25"] = "Target"; wv["A25"].font = BOLD
wv["A26"] = "DIAN expected cost ($/ADS)"; wv["C26"] = f"={N['pdian']}*{N['dian']}*10^12/{N['shares']}*{N['ads']}/{N['s0']}"
wv["A27"] = "12-month target"; wv["C27"] = f"={N['wcash']}*C14+(1-{N['wcash']})*C23-C26"
wv["A28"] = "Expected total return incl. March dividend"; wv["C28"] = f"=(C27+B6)/{N['px']}-1"
wv["A29"] = "Price-implied return (see Python)"; wv["C29"] = 0.0539; wv["C29"].font = BLUE
wv["A30"] = "Cost of equity, median of implied, historical, CAPM"; wv["C30"] = f"=MEDIAN(C29,{N['hist']},B3)"
wv["A31"] = "Rating"; wv["C31"] = '=IF(C28<C30-0.05,"SELL",IF(C28>C30+0.05,"BUY","HOLD"))'
for a in ("C26", "C27"): wv[a].number_format = "$0.00"
for a in ("C28", "C29", "C30"): wv[a].number_format = "0.0%"
wv["C27"].fill = YEL; wv["C31"].font = BOLD
wv["A33"] = "Probabilities from CME options on 25 Nov 2026 (options_implied_odds.py), risk-neutral. Price-implied return needs a solver; model2.py prints it (5.39% on 28 Nov)."

wv["A35"] = "Primary method: EV/EBITDA sum of the parts, before the fund receivable (sotp_ev.py)"; wv["A35"].font = BOLD
for i, (l, v) in enumerate((("Low (other minorities 12.8 tn)", 8.38), ("Central", 8.93), ("High (other minorities 4.8 tn)", 9.49))):
    rr = 36+i; wv.cell(row=rr, column=1, value=l); wv[f"C{rr}"] = v; wv[f"C{rr}"].font = BLUE; wv[f"C{rr}"].number_format = "$0.00"
    wv[f"C{rr}"].comment = Comment("sotp_ev.py: peer EV/EBITDA (PBR, YPF for oil; TGS for pipelines), ISA at market with ISA's own 30 Sep 2026 net debt and minorities, after DIAN", "model")
wv["A39"] = "Target, primary method (central + FEPC receivable at face less a year at the policy rate)"; wv["C39"] = f"=C37+{N['fepcmid']}/(1+{N['policy']})*10^12/{N['shares']}*{N['ads']}/{N['s0']}"; wv["C39"].number_format = "$0.00"; wv["C39"].fill = YEL
wv["C39"].comment = Comment("Correction 28 Nov 2026: net debt is subtracted, so the receivable the fund owes Ecopetrol must be added (valuation_primary.py)", "model")
wv["A40"] = "Expected total return incl. March dividend"; wv["C40"] = f"=(C39+B6)/{N['px']}-1"; wv["C40"].number_format = "0.0%"
wv["A41"] = "Rating, primary method"; wv["C41"] = '=IF(C40<C30-0.05,"SELL",IF(C40>C30+0.05,"BUY","HOLD"))'; wv["C41"].font = BOLD
wv["A43"] = "Cross-checks"; wv["A43"].font = BOLD
wv["A44"] = "Dividend model on segment profit, probability-weighted, after DIAN (on integrated profit it is $5.75: valuation_primary.py)"; wv["C44"] = "=C14-C26"
wv["A45"] = "Sum of the parts at peer P/E, after DIAN"; wv["C45"] = "=C23-C26"
wv["A46"] = "Equal-weight blend (the old headline)"; wv["C46"] = "=C27"
for a in ("C44", "C45", "C46"): wv[a].number_format = "$0.00"
wv["A47"] = "Every cross-check is below the SELL line on its own; see robustness.py for 16 combinations."
style_sheet(wv, {"A": 48, "B": 12, "C": 14, "D": 10, "E": 10, "F": 10, "G": 10})

# ---------------- FEPC tracker ----------------
wf = wb.create_sheet("FEPC tracker")
wf["A1"] = "Monthly FEPC tracker: import parity at USGC spot x TRM vs effective producer income"; wf["A1"].font = Font(name=F, bold=True, size=13)
wf["A2"] = "Add a row each month: EIA USGC spot, the month's average TRM and the producer income CREG publishes, SICOM volumes, one fitted delivery cost. Reported quarters are in column C below."
header(wf, 4, ["Month", "USGC ULSD ($/gal)", "USGC gasoline ($/gal)", "TRM avg", "Days", "ACPM producer income (COP/gal)", "Gasoline producer income (COP/gal)", "Diesel gap", "Gasoline gap", "Accrual (COP tn)"])
import csv as _csv
mrows = list(_csv.DictReader(open(os.path.join(HERE, "..", "results", "fepc_index_monthly.csv"))))
days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
for i, mr in enumerate(mrows):
    rr = 5+i
    wf[f"A{rr}"] = mr["month"] + (" (1-17 Nov)" if i == 10 else " (futures)" if i == 11 else "")
    for c, v in (("B", float(mr["usgc_ulsd"])), ("C", float(mr["usgc_gasoline"])), ("D", float(mr["trm"])), ("E", days[i]),
                 ("F", float(mr["acpm_ip"])), ("G", float(mr["gasoline_ip"]))):
        wf[f"{c}{rr}"] = v; wf[f"{c}{rr}"].font = BLUE
    wf[f"H{rr}"] = f"=E{rr}*1000*{N['vd']}*(B{rr}*42*D{rr}+{N['adder']}-F{rr}*42)/10^12"
    wf[f"I{rr}"] = f"=E{rr}*1000*{N['vg']}*(C{rr}*42*D{rr}+{N['adder']}-G{rr}*42)/10^12"
    wf[f"J{rr}"] = f"=H{rr}+I{rr}"
    for c in "HIJ": wf[f"{c}{rr}"].number_format = "0.00"
    for c in "BC": wf[f"{c}{rr}"].number_format = "0.000"
    for c in "DFG": wf[f"{c}{rr}"].number_format = "#,##0"
wf["A18"] = "Quarter"; wf["B18"] = "Tracker"; wf["C18"] = "Reported"
for k, (q, a, b, rep) in enumerate((("Q1-26", 5, 7, 1.181), ("Q2-26", 8, 10, 4.818), ("Q3-26", 11, 13, 4.084), ("Q4-26E", 14, 16, None))):
    rr = 19+k; wf[f"A{rr}"] = q; wf[f"B{rr}"] = f"=SUM(J{a}:J{b})"; wf[f"B{rr}"].number_format = "0.00"
    if rep: wf[f"C{rr}"] = rep; wf[f"C{rr}"].font = BLUE
wf["A24"] = "Year-end 2026E balance"; wf["B24"] = "=11.4+B22-1.555"; wf["B24"].number_format = "0.0"
wf["A25"] = "11.4 = receivable at 30 Sep (3Q26 release); 1.555 = TES due 15 Dec (Resolution 00368)."
style_sheet(wf, {"A": 22, "B": 14, "C": 16, "D": 10, "E": 7, "F": 18, "G": 18, "H": 11, "I": 12, "J": 14})


# ---------------- Three statements ----------------
w3 = wb.create_sheet("3 statements")
w3["A1"] = "Integrated income statement, cash flow and balance sheet (COP tn)"; w3["A1"].font = Font(name=F, bold=True, size=13)
w3["A2"] = "Column B is reported (9M26 income statement, 30 Sep 2026 balance sheet, 3Q26 release tables 1-3). C is Q4 2026E. D-G are full years, with EBITDA and the FEPC accrual linked to Base."
header(w3, 3, ["", "9M26A / Sep-26A", "Q4-26E", "2027E", "2028E", "2029E", "2030E"])
C3 = ["B", "C", "D", "E", "F", "G"]; BASE = {"D": "B", "E": "C", "F": "D", "G": "E"}
def put(r, label, vals, fmt="0.0", bold=False):
    w3.cell(row=r, column=1, value=label).font = BOLD if bold else BLK
    for c, v in zip(C3, vals):
        if v is None: continue
        cell = w3[f"{c}{r}"]; cell.value = v; cell.number_format = fmt
        cell.font = BLUE if not (isinstance(v, str) and v.startswith("=")) else (GRN if "Base!" in str(v) or "Inputs!" in str(v) else BLK)
w3["A4"] = "Assumptions"; w3["A4"].font = BOLD
put(5, "Financial result, % of average gross debt", [None, 0.0719, 0.0719, 0.0719, 0.0719, 0.0719], "0.0%")
put(6, "Other taxes and items below EBITDA (a year)", [None, 3.86, 3.86, 3.86, 3.86, 3.86])
put(7, "Effective income tax rate", [None, 0.373, 0.36, 0.35, 0.35, 0.35], "0.0%")
put(8, "Minorities' share of consolidated profit", [None, 0.172, 0.172, 0.172, 0.172, 0.172], "0.0%")
put(9, "D&A", [None, 3.9, 15.5, 15.5, 15.5, 15.5])
put(10, "Capex", [None, 6.0, 25.0, 25.0, 25.0, 25.0])
put(11, "Minority dividends paid", [None, 0.3, 2.9, 2.9, 2.9, 2.9])
put(12, "EBITDA margin (revenue memo only)", [None, 0.452, 0.42, 0.42, 0.42, 0.42], "0.0%")
w3["A13"] = "Financial result 9M26 COP 6.45 tn annualised over Sep-26 gross debt 119.5 tn. Other taxes 9M26 2.90 tn annualised. Tax 9M26 37.3%. Minorities 9M26 17.2%."
w3["A15"] = "Income statement"; w3["A15"].font = BOLD
put(16, "Revenue (memo: EBITDA / margin)", [103.887] + [f"={c}17/{c}12" for c in C3[1:]])
put(17, "EBITDA", [47.003, 17.333] + [f"=Base!{BASE[c]}23" for c in C3[2:]])
put(18, "D&A", [11.320] + [f"={c}9" for c in C3[1:]])
put(19, "Other taxes and items", [2.897, "=C6/4"] + [f"={c}6" for c in C3[2:]])
put(20, "Operating result", [f"={c}17-{c}18-{c}19" for c in C3])
put(21, "Financial result, net", [6.348, "=C5*(B54+C54)/2/4"] + [f"={c}5*({p}54+{c}54)/2" for p, c in zip(C3[1:], C3[2:])])
put(22, "Profit before tax", [26.438] + [f"={c}20-{c}21" for c in C3[1:]])
put(23, "Income tax", [9.874] + [f"={c}22*{c}7" for c in C3[1:]])
put(24, "Consolidated profit", [f"={c}22-{c}23" for c in C3], bold=True)
put(25, "Minorities", [2.855] + [f"={c}24*{c}8" for c in C3[1:]])
put(26, "Profit to Ecopetrol shareholders", [f"={c}24-{c}25" for c in C3], bold=True)
put(27, "Segment build profit (Base sheet)", [13.709, 5.518] + [f"=Base!{BASE[c]}24" for c in C3[2:]])
put(28, "Difference, integrated minus segment", [f"={c}26-{c}27" for c in C3])
w3["A29"] = "9M26 financial result shown net of the COP 0.1 tn business-combination gain so the column ties to reported profit before tax. Q4-26 segment profit is model2.py's quarter estimate."
w3["A31"] = "Cash flow"; w3["A31"].font = BOLD
put(32, "Consolidated profit", [None] + [f"={c}24" for c in C3[1:]])
put(33, "D&A", [None] + [f"={c}18" for c in C3[1:]])
put(34, "FEPC accrued", [None, 3.240] + [f"=Base!{BASE[c]}26" for c in C3[2:]])
put(35, "FEPC collected (TES, cash or offset)", [None, 1.555] + [f"={p}46" for p in C3[1:-1]])
put(36, "Cash from operations", [None] + [f"={c}32+{c}33-({c}34-{c}35)" for c in C3[1:]], bold=True)
put(37, "Capex", [None] + [f"=-{c}10" for c in C3[1:]])
put(38, "Free cash flow", [None] + [f"={c}36+{c}37" for c in C3[1:]], bold=True)
put(39, "Ecopetrol dividends", [None, 0, f"=-{N['payout27']}*(B26+C26)"] + [f"=-{N['payout']}*{p}26" for p in C3[2:-1]])
put(40, "Minority dividends", [None] + [f"=-{c}11" for c in C3[1:]])
put(41, "Net borrowing", [None, 0, 0, 0, 0, 0])
put(42, "Change in cash", [None] + [f"=SUM({c}38:{c}41)" for c in C3[1:]], bold=True)
w3["A43"] = "Taxes paid equal tax expense, and working capital other than the FEPC is held flat. FEPC collected in a year = last year-end balance (the Treasury pays the prior year in TES); TES count as cash."
w3["A45"] = "Balance sheet"; w3["A45"].font = BOLD
put(46, "FEPC receivable", [11.4] + [f"={p}46+{c}34-{c}35" for p, c in zip(C3, C3[1:])])
put(47, "Cash and cash equivalents", [13.290] + [f"={p}47+{c}42" for p, c in zip(C3, C3[1:])])
put(48, "Investment portfolio and other financial assets", [5.713] + [f"={p}48" for p in C3[:-1]])
put(49, "Other receivables", [53.019] + [f"={p}49" for p in C3[:-1]])
put(50, "Inventories", [11.289] + [f"={p}50" for p in C3[:-1]])
put(51, "Tax assets", [19.050] + [f"={p}51" for p in C3[:-1]])
put(52, "PP&E, natural resources, right-of-use, intangibles", [186.037] + [f"={p}52+{c}10-{c}9" for p, c in zip(C3, C3[1:])])
put(53, "Associates, goodwill and other assets", [15.360] + [f"={p}53" for p in C3[:-1]])
put(54, "Gross debt", [119.515] + [f"={p}54+{c}41" for p, c in zip(C3, C3[1:])])
put(55, "Trade payables", [19.253] + [f"={p}55" for p in C3[:-1]])
put(56, "Other liabilities and provisions", [59.439] + [f"={p}56" for p in C3[:-1]])
put(57, "Equity, Ecopetrol shareholders", [88.070] + [f"={p}57+{c}26+{c}39" for p, c in zip(C3, C3[1:])])
put(58, "Minority interests", [28.881] + [f"={p}58+{c}25+{c}40" for p, c in zip(C3, C3[1:])])
put(59, "Total assets", [f"=SUM({c}46:{c}53)" for c in C3], bold=True)
put(60, "Total liabilities and equity", [f"=SUM({c}54:{c}58)" for c in C3], bold=True)
put(61, "Check (should be zero)", [f"=ROUND({c}59-{c}60,6)" for c in C3])
put(63, "Gross debt / EBITDA", [None, "=C54/(B17+C17)"] + [f"={c}54/{c}17" for c in C3[2:]], "0.00x")
put(64, "Net debt / EBITDA", [None, "=(C54-C47-C48)/(B17+C17)"] + [f"=({c}54-{c}47-{c}48)/{c}17" for c in C3[2:]], "0.00x")
put(65, "Dividend per share to all holders (COP)", [None, None] + [f"=-{c}39*10^12/{N['shares']}" for c in C3[2:]], "#,##0")
w3["A66"] = "Sep-26 balance sheet condensed from the 3Q26 release: FEPC 11.4 tn taken out of trade receivables; other liabilities = employee benefits, tax, provisions and other."
style_sheet(w3, {"A": 52, **{c: 13 for c in C3}})

# ---------------- Sensitivity (static, from model2.py) ----------------
ws = wb.create_sheet("Read me")
lines = ["How to use this workbook",
         "Change blue cells on Inputs. Base, Bear and Bull rebuild 2027-2032; Bridge runs sources and uses for 2027-28; Valuation gives the target and the rating.",
         "3 statements ties income statement, cash flow and balance sheet from the reported 30 Sep 2026 balance sheet; the check row must read zero. The primary valuation method is the EV/EBITDA sum of the parts; the dividend model and P/E parts are cross-checks.",
         "Bear and Bull move the whole Brent strip by 15 dollars from whatever Inputs!shift is, and the peso moves with oil at the elasticity on Inputs.",
         "The FEPC tracker is the monthly diesel and gasoline gap. Add a row each month and compare the quarter with the reported accrual.",
         "Every fitted parameter comes from model2.py in the same repo. If you refit, paste the new values into Inputs.",
         "Not investment advice. Figures as of 27-28 November 2026."]
for i, l in enumerate(lines): ws.cell(row=1+i, column=1, value=l).font = BOLD if i == 0 else BLK
ws.column_dimensions["A"].width = 140
wb.move_sheet("Read me", offset=-7)
wb.save(OUT)
print("saved", OUT)
