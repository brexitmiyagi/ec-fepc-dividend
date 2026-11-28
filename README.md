# ec-fepc-dividend

Data and code behind my Seeking Alpha piece on Ecopetrol (EC), "The 2027 Dividend Is A Peak, And The Price Already Pays For It". SELL, 12-month target $8.86, written 28 November 2026.

The short version. The Finance Ministry's 2027 budget carries COP 8.4 trillion of Ecopetrol dividends to the Nation, COP 231 a share or 49% of my 2026 profit, not the 60% bulls talk about. Ecopetrol can pay it (gross debt 2.02x EBITDA at end-2027); the 2.5x ceiling only breaks in 2028 if the Treasury stops paying the fuel fund. Free cash flow to equity is about the dividend, organic reserve replacement was 72% over 2023-25 once royalty reclassifications are taken out, and the dividend falls to about $0.84 at the strip. Target $8.86 is half a dividend model ($6.83, three Brent cases at CME options odds, peso on its 2021-26 link) and half a sum of the parts ($12.19), less 35% of DIAN's claim. About -25% with the March dividend. SELL.

## How to run it

Python 3, standard library only. From anywhere:

    python scripts/fepc_and_cash.py

Every script reads from `data/` relative to its own folder. `results/` has the output of my run on 28 November 2026.

## What each script backs

- `model2.py`: the full driver model. Peso forward and the peso-oil elasticity, the surtax schedule, E&P per barrel, refining off the CME heating oil and RBOB strips, pipelines, ISA, Q4 2026 from October and November prices, the FEPC tracker, 2027-2032, the cash bridge and leverage grid, free cash flow to equity, the three cases, the sum of the parts net of the ISA debt, the target and the rating.
- `december_scenarios.py`: the December diesel decision three ways and the 2027 fund accrual under each.
- `valuation_primary.py`: the note's valuation. The EV/EBITDA sum of the parts as the primary method, the Brent the price needs on that method, the cost of equity at 10%, 11.9% and 14%, the dividend model on integrated profit, and the dividend path by year.
- `politics_event_study.py`: how EC traded the change of government (first round, runoff, inauguration, new board, the fracking speech, the asset-sale report) against the Brent ETF and the LatAm 40 ETF.
- `tes_trade.py`: the TES 2s15s steepener. BanRep's zero curve (1, 5, 10 years) refitted each month-end to read 2 and 15 years, history and percentile since 2010, carry and roll-down funded at the 12.25% policy rate, DV01 notionals, and the Investing.com par spread as a second source.
- `build_model_xlsx.py`: the Excel model, now with an integrated three-statement sheet (income statement, cash flow, balance sheet from the reported 30 Sep 2026 balance sheet; the check row is zero) and the EV/EBITDA sum of the parts as the primary valuation method.
- `fepc_index.py`: the monthly fuel fund index two ways, same-month Gulf Coast spot and a half-month lag, with the miss log against Ecopetrol's reported quarters (results/fepc_index_both.csv, results/fepc_miss_log.csv).
- `MONTHLY-FEPC-INDEX.md`: how the monthly index is built and updated, with its record of misses.
- `price_implied_brent.py`: the Brent level at which my value earns the 11.9% cost of equity, for the blend and each half. The stock note's headline.
- `sotp_ev.py`: the sum of the parts on an EV/EBITDA basis, as a check on the P/E version.
- `event_study.py`: EC around the June fiscal plans, the board proposal and the dividend vote, against the LatAm ETF and Petrobras.
- `adjusted_deficit.py`: central government balance adjusted for the timing of the fuel subsidy, 2022-2026.
- `robustness.py`: the target and rating under every combination of my four choices (odds, terminal growth, March payout, peso link), and each valuation half on its own. All SELL.
- `fiscal_plumbing.py`: numbers for the companion macro note on the fuel subsidy. FEPC owed as % of GDP, how it was settled, and the 2027 bill against the dividend budget.
- `treasury_budget.py`: the Treasury's own Ecopetrol dividend budget for 2027 and how its 2025 and 2026 budgets did. This replaces the reaction function as the March base case.
- `fepc_index.py`: the monthly FEPC index. Gulf Coast spot x TRM against the producer income CREG publishes, times local volumes. Nothing fitted. Writes results/fepc_index_monthly.csv; I add a month each month.
- `reserves_organic.py`: reserve replacement with the royalty reclassification and purchases taken out.
- `options_implied_odds.py`: odds for the three Brent cases from CME options (25 Nov 2026 settlements).
- `ex_isa_multiple.py`: EV/EBITDA with ISA taken out at its own market value.
- `adr_premium.py`: weekly ADR premium to the Bogota shares over 52 weeks.
- `dian_interest.py`: how fast DIAN's claim grows and the implied rate.
- `state_take.py`: dividends, taxes and royalties to the Nation per barrel, 2021-2025 (first pass).
- `reaction_function.py`: the last five dividend votes against the FEPC balance. Superseded by the budget, kept for the record.
- `build_model_xlsx.py`: writes `ec_model.xlsx`, the same model in formulas with blue input cells, three case sheets, the bridge, valuation and a monthly FEPC tracker.
- `model.py`: my previous version (superseded by model2.py), kept for the record. Peso forward, segment profit for 2027-28, EPS, dividends, the dividend model, the sum of the parts, the pipeline-multiple table, DIAN grid, the target, the house rating test and the sensitivity grid.
- `dividend_path.py` is superseded by model.py for the dividend path (it holds the peso flat); kept for the record.
- `cash_conversion.py`: capex above depreciation against profit, 2023-25, which is why the dividend model gets half the weight.
- `peers.py`: forward P/E for EC, Petrobras and YPF on Seeking Alpha consensus.
- `dividend_offsets.py`: payout history on local profit and the 2022-24 offsets; the board's 110 against the meeting's 121 in 2026.
- `dividend_scenarios.py`: the March 2027 routes at the peso forward.
- `state_ledger.py`: the FEPC, VAT refunds and the DIAN claim per ADS; the January VAT refund sale.
- `fepc_and_cash.py`, `reserve_math.py`, `rates_compare.py`, `carry_cost.py`: the FEPC flows, the reserve, rate comparisons and carrying cost.
- `superseded/`: my first pass, one regression of total profit on Brent with the peso held flat. It mixed IFRS (20-F) and local profit and overstated how far profit falls. Kept so anyone can see what changed.

## Sources

- Ecopetrol 3Q26 results: https://www.sec.gov/Archives/edgar/data/1444406/000129281426005289/ex99-1.htm
- Ecopetrol H1 2026 6-K: https://www.sec.gov/Archives/edgar/data/1444406/000110465926124206/ec-20260630x6k.htm
- Ecopetrol 2025 20-F (Article 71 of Law 2559 of 2025, offsets, reserve, dividend rules): https://www.sec.gov/Archives/edgar/data/1444406/000110465926053172/ec-20251231x20f.htm
- FEPC payment in TES, Resolution 2225: https://www.sec.gov/Archives/edgar/data/1444406/000129281426004776/ex99-1.htm
- 2034 notes pricing: https://www.sec.gov/Archives/edgar/data/1444406/000129281426005203/ex99-1.htm
- Q3 release date moved: https://www.sec.gov/Archives/edgar/data/1444406/000129281426005189/ex99-1.htm and the original date: https://www.sec.gov/Archives/edgar/data/1444406/000129281426005018/ex99-1.htm
- Fitch affirmation: https://www.sec.gov/Archives/edgar/data/1444406/000129281426004960/ex99-1.htm
- CARF technical document on the MFMP 2026 (Cuadro 7): https://www.camara.gov.co/wp-content/uploads/2026/07/informes_comision/4/Documento-tecnico-CARF-MFMP-2026_5097.pdf
- EIA Brent spot: https://www.eia.gov/dnav/pet/hist/RBRTEM.htm
- CME Brent settlements: https://www.cmegroup.com/markets/energy/crude-oil/brent-crude-oil.settlements.html
- Damodaran country risk: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html
- Colombia Yankee pricing: https://www.larepublica.co/economia/banco-de-bogota-advirtio-que-tasa-de-bonos-globales-del-gobierno-bordea-15-en-pesos-4513120
- TES 10-year and CDS: https://www.larepublica.co/economia/los-tes-a-10-anos-superan-13-y-colombia-tiene-mayor-riesgo-pais-que-brasil-y-mexico-4507217
- Q1 2026 report (VAT refund rights sale): https://files.ecopetrol.com.co/web/esp/inversionista/reporte-1t-2026.pdf
- H1 2026 interim financial statements (notes 7, 10.1, 22.1.1): https://www.sec.gov/Archives/edgar/data/1444406/000110465926124206/ec-20260630xex99d1.htm
- Parent-only H1 2026 statements: https://files.ecopetrol.com.co/web/esp/estadosfinancieros/notas-ef-separado-2q2026.pdf
- TRM: Banco de la República official rate, via datos.gov.co

## Things to be careful with

- Local vs IFRS. Ecopetrol's press releases and the dividend use Colombian IFRS; the 20-F uses IASB IFRS. 2025 profit was COP 9,029 bn local and 10,488 bn IFRS. The 2023-25 segment history in model.py is IFRS (only basis with segment detail); 2026 onward is local.
- The pipeline value (15 years of flat dollar profit) is a judgement.
- ISA's price is the 27 Nov close on TradingView, cross-checked against La República's intraday range. TES yields are from 16 October.

- The FEPC accrual is a balance roll (closing minus opening plus payments). The H1 6-K also mentions a COP 13.3 trillion increase in receivables "due to FEPC accruals", which is bigger than my roll. If some FEPC was settled against taxes, the true accrual is bigger than mine and my number is the floor.
- The E&P fit is five reported periods. Residuals are about ±12,000 pesos a barrel. Treat 2028 profit as a range.
- The 2034 Republic yield is a straight line between October's 2032 and 2037 Yankees. The Damodaran premium is from January 2026.
- The dividend held flat forever is generous for a company with 7.8 years of proved reserves.
- The peso runs at the covered-interest forward from the 28 November TRM of 3,498.46, moved with Brent at the 2005-2026 elasticity (-0.12). Since 2021 the link is close to zero (-0.016), so the cases may overstate how much the peso cushions oil.
- The DIAN figures mix dates: assessments and interest at June 2026, FEPC at September. Interest keeps accruing. Ecopetrol books no provision because its advisers put its chance of winning above 50%.
- The 78-cent VAT sale price includes time value for an unknown refund date, so it isn't a pure credit mark.
- Year-end FEPC estimates (COP 12 to 14.6 trillion) are bank and press figures. Management guided COP 8 to 12 trillion in the second quarter and didn't repeat it in the third.
- The 2027 budget annex is inconsistent on Ecopetrol: one page credits higher profit from a 25.3% Brent rise, another says 2027 net profit is lower. The per-share dividend (COP 231) doesn't depend on which; the implied payout does (49% on my profit, about 64% on a lower one).
- The 2025 Ecopetrol dividend to the Nation is COP 9.6 trillion in the budget annex and 7,786 bn in the fiscal council's table. I use the council's, the same table the 2027 figure comes from.
- The lagged index fits better but has two fitted choices (lag, delivery cost COP 47,750 a barrel) on three quarters. Both versions run until Q4 is reported.
- The September TES (COP 684 bn) look held: the parent's non-current other financial assets went from COP 7 bn to 687 bn in Q3. Confirm in the Q3 notes.
- Royalties in cash from 2026 (nine fields, Res. 977 of 2025): H1 cash royalties COP 1,790 bn vs 476; ANH purchases 2,515 vs 3,603. Roughly neutral on cost.

## Things I couldn't do

- Consensus line by line: I don't have Bloomberg or Visible Alpha. data/consensus_seeking_alpha_2026_11_27.csv has what Seeking Alpha publishes (revenue, EBITDA, EPS, DPS).
- Monthly SICOM volumes and the fund's liquidations by beneficiary: not public in a form I could read. A derecho de petición to the Energy and Finance ministries asks for both.
- The 15-year TES zero rate is extrapolated from BanRep's 10-year point; the three decay values in tes_trade.py show it moves the spread by about 3bp.

- Central government balances for 2015-2021 aren't in a document I could read as text this session. The reaction function is superseded by the Treasury's budget anyway.
- State-take ledger: 2023's total transfers and the 2015-2020 years aren't filled in, and the split into royalties, taxes and dividends by year needs the Spanish sustainability reports.
- The local share price for 27 November differs by source (2,370 on Investing.com, 2,385 on TradingView). The ADR premium series uses Investing.com weekly closes throughout.
- FEPC index volumes are SICOM's national first-half 2026 sales (via Somos Uno, reported by La Republica), 90% fossil, used for every month. One delivery cost (COP 28,000 a barrel) is fitted on Q1-Q3. Producer income June to August is held at the 4 May level because CREG shows retail unchanged and attributes the June step to the wholesale margin.
- I couldn't find short interest or options implied volatility for EC from a source I could check, so neither is in the post.
- I found no ship-or-pay contract on the trunk pipelines in the filings (the one exhibit I found is a storage store-or-pay), so pipeline volumes are not treated as contracted.
- Brava's minority holders: the E&P fit is on reported segment EBITDA and I haven't separated what belongs to Brava's other holders.

## Corrections

- The headline Brent ($109/$99) was solved on the old blend of cash and parts. On the primary method it's $104/$94, HOLD at $101/$91.
- The dividend model used the segment build's profit; it now uses the integrated three statements in every year and case (valuation_primary.py). Cash value $5.75 at 11.9%, from $6.18.
- December odds were anchored on the previous government's 2024 climbdown. Revised for the new government's record: full freeze 60%, freeze with private and official vehicles moved 20%, one COP 400 rise 15%, march to parity 5%.

- The note called the 2027 budget's two explanations of the Ecopetrol dividend a contradiction. They may be against different baselines, so the note now just says the budget explains the number two ways.
- The 2025 dividend basis: the fiscal council's COP 7,786 bn is exactly COP 214 a share times the Nation's 36.38 bn shares. The annex's COP 9.6 tn "girados" doesn't tie to its own table of financial surpluses (21.8 tn, which matches the council's). The miss record uses the council's table throughout.
- Management's COP 8-12 tn range is now sourced: Ecopetrol 2Q26 release (3 Aug 2026), "expected to remain within a range of approximately COP 8 trillion to COP 12 trillion". The 3Q26 release and call give no range.
- The year-end receivable call is now split: a Q4 accrual call (above COP 2.5 tn) and a balance call that states the payment assumed (COP 1.555 tn on 15 Dec, Resolution 00368, and nothing else).

- The stock note said royalties are paid in cash on five big contracts. The H1 notes say nine fields (the 2025 reserves release names six). Fixed.

- Fund volumes were my estimate (150 kbd diesel, 131.7 gasoline). Now SICOM national data plus one fitted delivery cost. Q4 2026 index 3.67 -> 3.24; year-end receivable 13.5 -> 13.1.
- ISA net debt now from ISA's own 30 Sep 2026 statements (31.2 tn), not a press report; ISA's own minorities included in its EV. EV-basis sum of the parts $8.38-9.49 after DIAN; ex-ISA EV/EBITDA 3.4x.

- The first draft of the macro note said the subsidy was off the central government's books when paid in TES. It isn't: the fiscal council's document shows the 2026 TES payments booked as central government spending (COP 3.2 tn). The note now says the subsidy lands a year late.
- The P/E-basis sum of the parts is the generous one. On EV/EBITDA it is $6.0 to $8.0 (sotp_ev.py), not 'barely different'.

- My first FEPC tracker fitted the producer income and got diesel and gasoline the wrong way round (the total came out close because the volumes are similar). fepc_index.py now uses the published numbers.
- The options odds were first computed with a Python closure that picked up the 2028 contract's smile. Fixed in options_implied_odds.py; the odds are 40/27/34.
