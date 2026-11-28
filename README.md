# ec-fepc-dividend

Data and code behind my Seeking Alpha piece on Ecopetrol (EC), "Sell Into A March Dividend That Is Really A Debt Settlement", and a companion note on Colombia's fuel subsidy. SELL, value about $10.65 an ADS, written 28 November 2026.

The short version. The March dividend is the Nation's vote: it cast 90.9% of the shares present in March 2026, and the occasional reserve is released and re-voted every year. The Treasury budgets COP 231 a share. In 2022, 2023 and 2024, when the fuel fund (FEPC) owed Ecopetrol a lot, the meeting added an extraordinary dividend and netted the Nation's share against the fund. Netting the 2026 balance in full means about COP 284 to 308 a share. That cheque comes out of a receivable already on the balance sheet: neutral at book, worth about 15 to 16 cents an ADS to a minority holder at market. On a sum of the parts at peer EV/EBITDA, with the receivable added back, the price needs Brent at about $97 in 2027 and $87 in 2028; the CME strip is $84 and $74.

## How to run it

Python 3, standard library only. From anywhere:

    python scripts/fepc_and_cash.py

Every script reads from `data/` relative to its own folder. `results/` has the output of my run on 28 November 2026.

## What each script backs

- `sotp_table.py`: the sum of the parts behind the $10.70 base value as one table, my 2026-28 EBITDA and EPS against consensus, the rating bands (SELL below a 6.9% expected return, BUY above 16.9%), the HOLD and BUY prices, and the odds of a 3.0x multiple the price implies (57% just to break even).
- `credit_check.py`: Ecopetrol's November 2034 notes against Colombia's October bonds. About 320 bp over Treasuries, roughly 75 bp over the Nation interpolated to the same maturity.
- `dps_forecast.py`: my forecast for the March 2027 dividend as a distribution with two humps (COP 285-305 about two times in three, otherwise 220-255), from: profit range, the ordinary payouts since 2022 and the budget's, and netting at my odds and the 2023/2024 precedents. Prints the robustness runs.
- `cost_of_delay.py`: what the late payment has cost Ecopetrol since 2021, the balance charged at the 1-year TES zero rate, less the one compensation paid (COP 128 bn in 2026), gross and beyond one quarter's normal lag.
- `ex_day_check.py`: whether EC falls by more than the dividend on the ex-date. On raw closes it does, on average; after the dividend and the day's market move it doesn't.
- `h1_receivables_tieout.py`: ties the H1 commentary's COP 13.3 tn to the cash-flow swing and the fund accrual to note 7. Fails loudly if either breaks.
- `banrep_transfers.py`: the central bank's profit to the Treasury three ways (approved, fiscal table, budget execution), for the macro note.
- `multiple_history.py`: Ecopetrol's trailing EV/EBITDA against Petrobras at each year-end 2016-2024 from the 20-F XBRL (data/ec_pbr_multiple_history_inputs.csv), the peer groups, and the fair oil multiple that history implies.
- `scenarios.py`: the probability-weighted value (oil at CME options odds x multiple at 2.4x or 3.0x), the bull case sized piece by piece (record refining margin, ISA sale at a control premium, 3.0x, oil +$15), and value at different pesos with net debt in pesos or dollars.
- `dividend_event_adjusted.py`: the dividend event study on abnormal returns (EC against its fitted link to ILF and Brent); parameters in data/dividend_event_abnormal_returns.csv.
- `data/street_ratings_2026_11_28.csv`: Wall Street ratings and targets as Seeking Alpha showed them on 28 Nov 2026.
- `multiples_and_nav.py`: the oil EV/EBITDA the price implies (about 2.9x), value and rating at 2.4x to 4.0x against the European median (3.7x), and a proved-reserves value from the 20-F standardized measure repriced to the strip with the oil surtax.
- `dividend_event_study.py`: EC against ILF and BNO from each board dividend proposal to the ex-date and for 20 days after, 2022-2026.
- `pair_trade.py`: short EC against Petrobras or the Brent fund, hedge ratios, correlation, what risk is left and the dividend carry.
- `reserve_and_netting.py`: who decides the dividend (the March 2026 vote, the reserve released and re-voted, art. 155 and 454 of the Commercial Code), the 2022-2026 dividend against the fund balance, and the dividend that would net the 2026 balance in full.
- `november_drop.py`: EC's fall from 13 to 19 November split into US market, Latin America, oil and what's left, with down-day betas and the ADR against the local share.
- `diesel_users.py`: why El Nino diesel for grid power plants doesn't enter the fund, and what share of fund diesel the government's targeted reform assumes private and official vehicles burn.
- `data/fepc_settlement_ledger.csv`: every FEPC liquidation and payment to Ecopetrol I could document since 2022, with resolution numbers, instrument (cash, TES, dividend offset) and source.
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

- Colombia's October 2026 dollar bonds, SEC term sheets: https://www.sec.gov/Archives/edgar/data/917142/000119312526432368/d136963dfwp.htm , https://www.sec.gov/Archives/edgar/data/917142/000119312526432372/d135929dfwp.htm , https://www.sec.gov/Archives/edgar/data/917142/000119312526432374/d143915dfwp.htm
- Ecopetrol 7.875% notes due 2034, term sheet filed with the SEC 10 Nov 2026: https://www.sec.gov/Archives/edgar/data/1444406/000110465926124652/tm2628950d2_fwp.htm ; order book from Portafolio, 9 Nov 2026: https://www.portafolio.co/negocios/empresas/ecopetrol-logro-colocar-us-2-000-millones-en-bonos-y-recibio-ofertas-por-us-6-930-millones-record-en-cinco-anos-506032
- US Treasury daily par yield curve: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve
- Ecopetrol shareholders' meeting minutes, 27 March 2026 (Acta 050; profit distribution, the ministry's counter-proposal, votes): https://files.ecopetrol.com.co/web/esp/documentos/260327acta-aga050ecp.pdf
- Ecopetrol, decisions of the extraordinary meeting of 15 September 2026: https://files.ecopetrol.com.co/web/esp/informacion%20relevante/agae-15sep-esp.pdf
- Ecopetrol Q2 and Q3 2026 earnings call transcripts (Seeking Alpha): https://seekingalpha.com/article/4930152 and https://seekingalpha.com/article/4967936
- MHCP/MME technical concept on large consumers (Nov 2023), quoting Decree 1073 of 2015: https://www.minenergia.gov.co/documents/11211/3._Concepto_tecnico.pdf
- PGN income execution, December 2025 (Portal de Transparencia Economica): https://www.pte.gov.co/es/ingresos-2025-seguimiento-ejecuci%C3%B3n
- Banco de la Republica 2024 profit and transfer: https://banrep.gov.co/es/noticias/banrep-obtuvo-utilidad-2024
- Peso in November (Bloomberg data via Bloomberg Linea): https://www.bloomberglinea.com/mercados/peso-colombiano-es-la-peor-moneda-del-mundo-en-noviembre-pero-goldman-cree-en-una-recuperacion/
- ACP year-end estimate, 9 Nov 2026 (El Tiempo): https://www.eltiempo.com/economia/sectores/mantener-congelado-el-diesel-sumaria-14-billones-a-la-crisis-fiscal-de-colombia-el-precio-deberia-subir-8-3599236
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

- The EC/Petrobras history is trailing EV/EBITDA on reported numbers, with impairments inside operating profit. From 2021 Ecopetrol includes ISA, so only 2016-2020 is a clean comparison. Today's 1.21 compares the forward oil-only multiple the price implies with Petrobras's forward multiple, which isn't the same basis.
- The scenario odds on the multiple (65/35) are my judgement. The oil odds are from options.
- The abnormal returns were fitted in my browser session on Seeking Alpha daily closes; the CSV holds the fitted parameters and sums, not the daily data.
- The reserves value scales SEC per-barrel revenue with Brent and holds per-barrel costs in dollars. It ignores probable reserves and Brava, and the SEC cost lines may not match the pipeline tariffs in the parts. I show it with and without a 30% haircut.
- Forward EV/EBITDA multiples are Seeking Alpha's FY1 figures on 28 Nov 2026; I apply them to my 2027 EBITDA.
- The event study has six events, two of them without an extraordinary dividend, and June 2022 overlaps the presidential runoff. It's a pattern, not a law.
- The 79% Ecopetrol share of the fund balance is from June 2026 (Q2 call). The full-netting dividend (COP 284-308) uses it for the year-end balance.
- The November decomposition is a regression on six months of daily data. The residual (4.5 to 7.4 points) is consistent with Colombia-specific risk that week, but I can't prove the cause.
- The thermal-diesel point rests on the rules (Decree 1073 of 2015, Decree 0763 of 2024), not on SICOM data by user, which isn't public.
- Local vs IFRS. Ecopetrol's press releases and the dividend use Colombian IFRS; the 20-F uses IASB IFRS. 2025 profit was COP 9,029 bn local and 10,488 bn IFRS. The 2023-25 segment history in model.py is IFRS (only basis with segment detail); 2026 onward is local.
- The pipeline value (15 years of flat dollar profit) is a judgement.
- ISA's price is the 27 Nov close on TradingView, cross-checked against La República's intraday range. TES yields are from 16 October.

- The FEPC accrual is a balance roll (closing minus opening plus payments). The H1 2026 interim statements' note 7 gives the accrual directly: COP 5,999 bn of revenue in the half, which matches the roll. The COP 13.3 trillion "increase in receivables" in the H1 commentary is the year-on-year swing in the cash-flow line (an increase of 8,636 bn in H1 2026 against a decrease of 4,687 bn in H1 2025), not a bigger accrual, and none of the fund was settled against taxes in the half.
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

- The credit cross-check (Ecopetrol dollar bonds against the Republic around fund events, from FINRA TRACE): FINRA's bond pages need its terms of use accepted, which I haven't done for this run.
- Diesel volumes by type of user: SICOM doesn't publish them. diesel_users.py backs out what the government's own estimate implies instead.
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

- I published the March dividend forecast as a single COP 275. The distribution has two humps and only 1% of outcomes fall between 265 and 285, so 275 was an average of two outcomes, not a forecast. It's now two outcomes with their odds.
- The piece said a price below about $12 would make me a buyer. On my own bands that's where it becomes a HOLD; BUY is below about $11.

- The README said the H1 6-K's COP 13.3 trillion increase in receivables might mean fund settlements against taxes, making my accrual a floor. It doesn't: 13.3 is the swing in the cash-flow line between H1 2025 and H1 2026, and note 7 gives an H1 accrual of 5,999 bn, which my roll matches.
- The ex-date drops bigger than the dividend: averaged over six ex-dates the raw drop is 116% of the dividend, but after taking out the day's ILF and Brent moves the unexplained part averages -0.6% with a 3.7% standard deviation (ex_day_check.py). The two big ones fell on 25 April 2023, when Petro asked his cabinet to resign, and on 3 April 2025, the day after the US tariff announcement.
- The central bank gap: the 2027 budget annex's fiscal table books the full COP 10.03 tn BanRep transfer in 2025; the 9.2 is from the annex's budget-execution text, a narrower basis (it shows 1.6 tn for 2024 against 9.2 transferred, most of which came in TES). 0.8 tn of 2025 is still unplaced (banrep_transfers.py).

- Headline value moved from a single $10.65 to a probability-weighted $11.55 (scenarios.py). Still SELL at every cost of equity tested.
- The event study's post-ex-date pattern weakens once EC's link to ILF and Brent is taken out (dividend_event_adjusted.py), so the timing call is now on the run-up into the ex-date, not the drop after it.
- 2022's dividend was COP 243 ordinary plus 37 extraordinary voted in March, plus 168 from the reserve in June (205 extraordinary in all). I had written 280 ordinary and 168 extraordinary.
- Robustness added: the SELL holds at Petrobras/YPF multiples and on proved reserves, but turns HOLD at 3.0x and BUY at the European median (multiples_and_nav.py). The piece now says so.
- The parts valuation subtracted end-2026 net debt but never added back what the fuel fund owes Ecopetrol. It now adds the year-end receivable (COP 13.1 to 14.2 tn on my index) at face less a year at the 12.25% policy rate, $1.69 an ADS. Value $8.96 -> $10.65 (range $10.58-10.72), return with the March dividend -24.1% -> -11.5%, Brent the price needs $104/$94 -> $97/$87, HOLD line $101/$91 -> $94/$84. Still SELL at a 10%, 11.9% and 14% cost of equity. The Excel shows $10.62 because its parts central is the rounded 8.93.
- The note said a netted dividend leaves minorities no better off. That's true at book. At market, where the receivable is worth less than face, full netting is worth about COP 28-30 a share, 15-16 cents an ADS, to a minority holder (reserve_and_netting.py).
- The occasional reserve was COP 21.1 trillion in the company's proposal. The meeting voted COP 20.7 trillion (the ministry took 0.45 tn of it into the dividend), about COP 503 a share, not 514.
- The 2025 dividend: the budget annex's COP 9.6 tn "girados por Ecopetrol" does tie to the budget's own total of dividends and profits (COP 18.8 tn executed in 2025) once the annex's COP 9.2 tn from the central bank is taken out. So 9.6 looks like everything except the central bank, not Ecopetrol alone. Ecopetrol says it paid the Nation 7,786 bn, and so does the fiscal council. My earlier note said the annex didn't tie to its table; it does, the label is what's off.
- Management's 2027 fund guidance (COP 1-3 tn at about $72 Brent) is now sourced to the Q2 call transcript (CFO Camilo Barco), not a press write-up.
- The March dividend call is changed before publication: from "between COP 200 and 280 (65%)" to "above COP 231 (60%)", with a linked call that part of the Nation's share is netted (65%). The 2022-2024 netting precedent made the old range too low at the top.
- El Nino diesel for thermal plants was listed as a soft spot. It isn't in the fund by rule (large consumers pay at least import parity since Aug 2024), so it's out of the soft spots.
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
