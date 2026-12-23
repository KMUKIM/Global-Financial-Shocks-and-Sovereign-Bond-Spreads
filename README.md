# Global Financial Shocks and Sovereign Bond Spreads

This project examines how sovereign bond spreads move with global financial conditions. Its starting question is whether treating emerging markets as a single group obscures country-specific relationships during periods of market stress. The quarterly panel spans 2007 Q1 through 2024 Q4 and covers the United States, Japan, and the United Kingdom as advanced economies and South Korea, South Africa, and Poland as emerging markets. The merged dataset contains 432 country-quarter observations.

- **Researcher** · Hyunjoon Kim, Kookmin University
- **Major** · Department of Commerce and Finance
- **Second major** · Department of AI, Big Data & Management
- **Faculty advisor** · Junyoung Lee, Assistant Professor, Department of Commerce and Finance, Kookmin University
- **Project period** · September–December 2025
- **FINAL-reports** · [FINAL-Reports Global-Financial-Shocks-and-Sovereign-Bond-Spreads](https://drive.google.com/file/d/1iyW_M1VDfgnZV_yOH4cf1ZrexYC1e-Kt/view?usp=sharing)
## Main results

| Model | Main estimate | Result |
| --- | --- | --- |
| **V1** | Emerging-market VIX slope adjustment during crises (VIX ≥ 25) | The emerging-market group interaction is **−0.0241** ($p=0.0148$) in the country fixed-effects model. |
| **V2** | Country-specific VIX slope adjustments during crises (VIX ≥ 25) | The interactions are **−0.0218** for South Korea ($p=0.0022$), **−0.0342** for Poland ($p<0.001$), and +0.0016 for South Africa ($p=0.813$). The fixed-effects within-$R^2$ rises from 0.260 in V1 to 0.578 in V2. |
| **V3** | Do reserves or the current account moderate the VIX response during crises? | The interactions provide limited evidence of a buffer in this specification. The estimates are −5.78 × 10⁻⁹ for reserves ($p=0.551$) and +0.00193 for the current account ($p=0.261$), on their original scales. |
| **V4** | Change in the VIX slope at VIX ≥ 30 in separate group models | The slope changes by **−0.0173** in advanced economies ($p=0.0102$) and **−0.1107** in emerging markets ($p=0.0127$). |
| **V5** | Country-specific spread difference between VIX ≥ 40 and VIX < 20 | The estimated spread is **1.63 percentage points higher** in South Korea ($p=0.0042$) and **1.21 points higher** in Japan ($p<0.001$). The confidence intervals for Poland, South Africa, and the United Kingdom include zero. |

V1 and V2 report incremental crisis slope adjustments relative to the advanced-economy reference group. V4 estimates the slope change separately within each economy group, and V5 estimates differences in spread levels. The estimates describe conditional associations in this sample. The panel p-values warrant caution because the standard errors are clustered at the country level and the sample contains six countries.

### Selected coefficient estimates

![Coefficient estimates and 95% confidence intervals for the crisis interactions in V1 and V2, the extreme VIX slope changes in V4, and the extreme VIX band in V5](figures/sovereign-spread-results.png)

## Research design

The dependent variable is the difference between country $i$'s sovereign bond yield and the corresponding U.S. yield in quarter $t$. The U.S. series is therefore zero by construction.

$$
\mathrm{Spread}_{i,t} = \mathrm{Yield}_{i,t} - \mathrm{Yield}_{\mathrm{US},t}.
$$

The global variables are the VIX, Brent crude oil prices, and Federal Reserve total assets. Domestic controls include capital flows, foreign exchange reserves, exchange rate volatility, CPI growth, real GDP growth, three-month yields, government debt, political stability, the current account balance, and nonperforming loans. A separate indicator records selected domestic political events in 2024. Each specification below uses its own subset and transformations of those variables.

| Model | Question | Specification |
| --- | --- | --- |
| V1 | Do global exposures differ between advanced and emerging markets in stressed quarters? | Pooled OLS, country fixed effects, and random effects using emerging-market and VIX ≥ 25 interactions |
| V2 | Which emerging markets have distinct exposures? | The same estimators with separate interactions for South Korea, South Africa, and Poland |
| V3 | Does exposure during stress vary with reserves or the current account balance? | Country fixed effects with reserve and current account interactions |
| V4 | Do the two economy groups differ across baseline, historical, and extreme-risk specifications? | Separate fixed-effects regressions using group-specific reserve measures and a VIX ≥ 30 specification |
| V5 | How do the patterns vary by country? | Country-by-country OLS with HAC standard errors and three lags, including a baseline, a VIX ≥ 25 model, historical indicators, and VIX bands |

The panel estimators use country-clustered standard errors. The notebook presents correlation heatmaps, variance inflation factors, and regression tables in model order. It retains the benchmark series for the U.S., so the country-specific U.S. regression has a constant dependent variable and its $R^2$ is undefined.

## Reproduce the notebook

Create a virtual environment from the repository root using Python 3.13.

```bash
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell. Install the dependencies and launch JupyterLab.

```bash
python -m pip install -r requirements.txt
python -m jupyterlab
```

Open [Sovereign Bond Spreads.ipynb](Sovereign_Bond_Spreads.ipynb) in the project root and choose **Run All Cells**. The notebook uses local input snapshots and regenerates 20 CSVs in `outputs/`.

| Path | Contents |
| --- | --- |
| `Sovereign_Bond_Spreads.ipynb` | Preprocessing overview, diagnostics, heatmaps, and V1–V5 results |
| `figures/` | Coefficient plot with 95% confidence intervals for selected results |
| `sovereign_spreads/` | The data pipeline, regression models, and result formatting |
| `inputs/` | Source data snapshots, including the four-country daily FX input and the VIX Excel workbook |
| `inputs/nbp/` | Annual Polish FX source files from 2007 to 2024. The pipeline reads the CSV versions. |
| `outputs/` | Daily and quarterly intermediate exports, the merged panel, and three augmented panels |

The principal export is [FINAL_PANEL_DATA.csv](outputs/FINAL_PANEL_DATA.csv). Its keys are `Country` and `observation_date`, with dates at the start of the quarter. The augmented exports contain the interaction terms used in V1–V3, respectively.

## Data sources

| Input under `inputs/` | Original source and series |
| --- | --- |
| `X_FedAssets_M_RAW.csv` | Board of Governors of the Federal Reserve System, total assets, via FRED ([WALCL](https://fred.stlouisfed.org/series/WALCL)) |
| `X_Oil_M_RAW.csv` | U.S. Energy Information Administration, Brent crude oil spot price, via FRED ([DCOILBRENTEU](https://fred.stlouisfed.org/series/DCOILBRENTEU)) |
| `X_VIX_M_RAW.xlsx` | Chicago Board Options Exchange, CBOE Volatility Index, via FRED ([VIXCLS](https://fred.stlouisfed.org/series/VIXCLS)) |
| `Daily_FX_Rates_4_Countries.csv` | Board of Governors, H.10 daily spot exchange rates, via FRED ([KRW](https://fred.stlouisfed.org/series/DEXKOUS), [JPY](https://fred.stlouisfed.org/series/DEXJPUS), [ZAR](https://fred.stlouisfed.org/series/DEXSFUS), [GBP](https://fred.stlouisfed.org/series/DEXUSUK)) |
| `nbp/archiwum_tab_a_*` | Narodowy Bank Polski (NBP), average exchange rates, [Table A CSV and XLS archives](https://nbp.pl/statystyka-i-sprawozdawczosc/kursy/archiwum-tabela-a-csv-xls/), 2007–2024 |
| `Y_Spreads_M_RAW.csv`, `Z_3MRate_M_RAW.csv`, `Z_Forex_M_RAW.csv` | Country-column extracts recorded as coming from [FRED](https://fred.stlouisfed.org/). The project notes give [DGS3MO](https://fred.stlouisfed.org/series/DGS3MO) for the U.S. three-month rate and IMF [TRESEGJPM052N](https://fred.stlouisfed.org/series/TRESEGJPM052N) for Japanese reserves as references. The complete country-to-series mapping was not retained. |
| `Z_CapitalFlow_Q_RAW.csv` | International Monetary Fund, [Balance of Payments](https://data.imf.org/Datasets/BOP), portfolio investment in debt securities, net incurrence of liabilities |
| `Z_CPI_M_RAW.csv` | International Monetary Fund, [Consumer Price Index](https://data.imf.org/Datasets/CPI) |
| `Z_Debt_A_RAW.csv` | International Monetary Fund, [World Economic Outlook](https://www.imf.org/en/publications/weo/weo-database/disclaimer), general government gross debt as a share of GDP (`GGXWDG_NGDP`). The release vintage was not retained. |
| `Z_GDP_Q_RAW.csv`, `Z_CurrentAccount_Q_RAW.csv` | OECD, [Quarterly real GDP growth](https://www.oecd.org/en/data/indicators/real-gross-domestic-product-gdp.html) (dataflow `DSD_NAMAIN1@DF_QNA_EXPENDITURE_GROWTH_OECD`, v1.1) and [Current account balance](https://www.oecd.org/en/data/indicators/current-account-balance.html) |
| `Z_PoliticalRisk_A_RAW.csv` | World Bank, [Worldwide Governance Indicators](https://datacatalog.worldbank.org/search/dataset/0038026/worldwide-governance-indicators), Political Stability and Absence of Violence/Terrorism estimate (`PV.EST`) |
| `Z_NPL_A_RAW.csv` | World Bank, [World Development Indicators](https://data.worldbank.org/indicator/FB.AST.NPER.ZS), bank nonperforming loans to total gross loans (`FB.AST.NPER.ZS`). Original data provider is the IMF's Financial Soundness Indicators. |

### Data licensing and reuse

The source-specific terms apply to third-party data in `inputs/` and to source data carried into the exports in `outputs/`. The exports are research adaptations. They include quarterly alignment, annual-to-quarterly filling or interpolation where specified, calculated spreads and exchange rate volatility, and model interaction terms. Cite the original providers and identify the transformations when sharing these exports.

| Provider | Reuse terms |
| --- | --- |
| **FRED and original providers** | Cite the originating provider and acknowledge FRED. FRED lists `WALCL`, `DCOILBRENTEU`, `DGS3MO`, and the four H.10 FX series above as public domain with attribution requested. Check each original series for the additional yield and reserve extracts before reusing or redistributing them. [FRED data copyright and terms](https://fred.stlouisfed.org/legal/), [EIA reuse policy](https://www.eia.gov/about/copyrights_reuse.php) |
| **Cboe VIX via FRED** | FRED lists `VIXCLS` as copyrighted with citation required. Credit Chicago Board Options Exchange and FRED, and retain the notice © 2016 Chicago Board Options Exchange, Inc. Confirm the permitted scope with Cboe before reposting the underlying series as a dataset or using it commercially. [FRED series notes](https://fred.stlouisfed.org/series/VIXCLS), [Cboe terms](https://www.cboe.com/terms/) |
| **Narodowy Bank Polski** | NBP's site terms allow personal or work-related copying and require acknowledgment with a link to NBP. An express permission for public redistribution of the original archive files was not identified in the cited terms. Confirm scope with NBP before mirroring the original CSV or XLS files. [NBP website terms, § 1(6–8)](https://static.nbp.pl/dokumenty/regulaminy/regulamin_nbppl.pdf) |
| **International Monetary Fund** | The IMF's Data Usage terms for eligible statistical data require source attribution and disclosure of material transformations. The IMF directs users to request permission for commercial reuse. [IMF Copyright and Usage](https://www.imf.org/en/About/copyright-and-terms) |
| **OECD** | The OECD's Data terms generally permit adaptation and redistribution, including commercial use, with attribution. Dataset-specific or third-party restrictions can apply. Preserve the attribution in any downstream license. [OECD Terms & Conditions, section 3](https://www.oecd.org/en/about/terms-conditions.html) |
| **World Bank** | The WGI catalog and the WDI nonperforming-loan indicator page label their data [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the World Bank, the dataset, and the underlying provider where identified. The World Bank's data terms include additional conditions. [World Bank Summary Terms of Use](https://data.worldbank.org/summary-terms-of-use) |

Source pages and terms reviewed on 23 December 2026.
