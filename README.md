# Global Financial Shocks and Sovereign Bond Spreads

This project examines how sovereign bond spreads move with global financial conditions. Its starting question is whether treating emerging markets as a single group obscures country-specific relationships during periods of market stress. The quarterly panel spans 2007 Q1 through 2024 Q4 and covers the United States, Japan, and the United Kingdom as advanced economies and South Korea, South Africa, and Poland as emerging markets. The merged dataset contains 432 country-quarter observations.

- **Researcher** · KIM HYUNJOON, Kookmin University
- **Major** · Department of Commerce and Finance
- **Second major** · Department of AI, Big Data & Management
- **Faculty advisor** · LEE JUN YONG, Assistant Professor, Department of Commerce and Finance, Kookmin University
- **Project period** · September–December 2025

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

## Selected findings

- **Country-level interactions improve within-country fit.** The fixed-effects within-$R^2$ rises from 0.260 in V1 to 0.578 in V2. In V2, the incremental VIX-by-crisis terms relative to the advanced-economy reference group are negative for South Korea (−0.0218, $p=0.0022$) and Poland (−0.0342, $p<0.001$). The corresponding estimate for South Africa is close to zero ($p=0.813$).
- **The V3 reserve and current account interactions are imprecisely estimated.** The p-values are 0.551 for reserves and 0.261 for the current account, providing limited evidence for either variable as a buffer in that specification.
- **The country-level VIX band estimates vary across both groups.** In V5, the estimate for the VIX ≥ 40 band relative to VIX < 20 is positive in South Korea (+1.63 percentage points, $p=0.0042$) and Japan (+1.21 percentage points, $p<0.001$).

These estimates describe conditional associations in the sample. The panel p-values warrant caution because standard errors are clustered across six countries.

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
| `sovereign_spreads/` | The data pipeline, regression models, and result formatting |
| `inputs/` | Source data snapshots, including the four-country daily FX input and the VIX Excel workbook |
| `inputs/nbp/` | Annual Polish FX source files from 2007 to 2024. The pipeline reads the CSV versions. |
| `outputs/` | Daily and quarterly intermediate exports, the merged panel, and three augmented panels |

The principal export is [FINAL_PANEL_DATA.csv](outputs/FINAL_PANEL_DATA.csv). Its keys are `Country` and `observation_date`, with dates at the start of the quarter. The augmented exports contain the interaction terms used in V1–V3, respectively.

## Data sources

| Provider | Variables and source pages |
| --- | --- |
| Federal Reserve Bank of St. Louis (FRED) | Sovereign yields, [Federal Reserve total assets](https://fred.stlouisfed.org/series/WALCL), [Brent crude](https://fred.stlouisfed.org/series/DCOILBRENTEU), [VIX](https://fred.stlouisfed.org/series/VIXCLS), reserves, three-month yields, and daily exchange rates |
| Narodowy Bank Polski | [Table A daily exchange rate archives](https://nbp.pl/en/statistic-and-financial-reporting/rates/archive-table-a-csv-xls/) |
| International Monetary Fund | [Balance of Payments](https://data.imf.org/en/Data-Explorer?datasetUrn=IMF.STA:BOP(21.0.0)), [Consumer Price Index](https://data.imf.org/en/Data-Explorer?datasetUrn=IMF.STA:CPI(5.0.0)), and the World Economic Outlook database |
| OECD | Real GDP growth and the [current account balance](https://www.oecd.org/en/data/indicators/current-account-balance.html) |
| World Bank | Political stability and [nonperforming loans](https://databank.worldbank.org/reports.aspx?source=2&series=FB.AST.NPER.ZS&country=) |
