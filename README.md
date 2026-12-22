# Global Financial Shocks and Sovereign Bond Spreads

This project examines how sovereign bond spreads move with global financial conditions. Its starting question is whether treating emerging markets as a single group obscures country-specific relationships during periods of market stress. The quarterly panel spans 2007 Q1 through 2024 Q4 and covers the United States, Japan, and the United Kingdom as advanced economies and South Korea, South Africa, and Poland as emerging markets. The merged dataset contains 432 country-quarter observations.

- **Researcher** · KIM HYUNJOON, Kookmin University
- **Major** · Department of Commerce and Finance
- **Second major** · Department of AI, Big Data & Management
- **Faculty advisor** · LEE JUN YONG, Assistant Professor, Department of Commerce and Finance, Kookmin University
- **Project period** · September–December 2025

## Main results

| Country | V2 crisis interaction | p-value | V5 extreme VIX band (pp) | p-value |
| --- | ---: | ---: | ---: | ---: |
| South Korea | −0.0218 | 0.0022 | +1.6285 | 0.0042 |
| South Africa | +0.0016 | 0.8128 | −0.3365 | 0.4659 |
| Poland | −0.0342 | <0.001 | +0.4646 | 0.4330 |
| Japan | — | — | +1.2084 | <0.001 |
| United Kingdom | — | — | −0.2409 | 0.5546 |

The V2 interaction estimates the additional VIX slope during quarters with VIX ≥ 25 relative to the advanced-economy group. The advanced economies share the reference slope. The V5 estimate compares the spread when VIX ≥ 40 with the spread when VIX < 20. Its units are percentage points (pp).

![Regression output for the selected V2 and V5 terms, showing coefficients, standard errors, test statistics, p-values, and 95% confidence intervals](figures/sovereign-spread-results.png)

Within-$R^2$ for the country fixed-effects model rises from 0.260 in V1 to 0.578 in V2 after allowing the three emerging markets to have separate interactions. In V3, the results provide limited evidence for reserves or the current account as a buffer, with interaction p-values of 0.551 and 0.261, respectively. The estimates describe conditional associations in this sample. The panel p-values warrant caution because standard errors are clustered across six countries.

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
| `figures/` | Exported regression tables for the main results |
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
