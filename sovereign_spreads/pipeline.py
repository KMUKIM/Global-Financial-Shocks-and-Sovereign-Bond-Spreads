"""Build the quarterly panel and model-specific interaction datasets."""

from pathlib import Path

import pandas as pd


COUNTRIES = ("KR", "US", "JP", "GB", "ZA", "PL")
ADVANCED = ("US", "JP", "GB")
EMERGING = ("KR", "ZA", "PL")
SHOCKS = ("VIX", "Oil", "Fed")
PANEL_INDEX = ["Country", "observation_date"]
ISO_CODES = dict(zip(("KOR", "USA", "JPN", "GBR", "ZAF", "POL"), COUNTRIES))
IMF_COUNTRIES = dict(zip((
    "Korea, Republic of", "United States", "Japan",
    "United Kingdom", "South Africa", "Poland, Republic of",
), COUNTRIES))

BASE_PANEL = "FINAL_PANEL_DATA.csv"
V1_PANEL = "FINAL_PANEL_AUGMENTED.csv"
V2_PANEL = "FINAL_PANEL_AUGMENTED_v2.csv"
V3_PANEL = "FINAL_PANEL_AUGMENTED_v3.csv"
NBP_DAILY = "NBP_PLN_Daily_Combined.csv"

# Order follows the original exported panel.
LOCAL_SERIES = {
    "Z_3M_Rates_Quarterly.csv": "3M",
    "Z_Capital_Flow_Quarterly.csv": "Capital",
    "Z_CPI_Growth_Quarterly.csv": "CPI",
    "Z_Current_Account_Quarterly.csv": "Current",
    "Z_Debt_to_GDP_Quarterly.csv": "Debt",
    "Z_Event_Dummy_Quarterly.csv": "Event_Dummy",
    "Z_Forex_Reserves_Quarterly.csv": "Forex",
    "Z_FX_Volatility_Quarterly.csv": "FX",
    "Z_GDP_Growth_Quarterly.csv": "GDP",
    "Z_NPL_Ratio_Quarterly.csv": "NPL",
    "Z_Political_Risk_Quarterly.csv": "Political",
    "Y_Spreads_for_Analysis_Quarterly.csv": "Spreads",
}
GLOBAL_SERIES = {
    "X_Global_Fed_Assets_Quarterly.csv": "Fed",
    "X_Oil_Price_Quarterly.csv": "Oil",
    "X_VIX_Quarterly.csv": "VIX",
}


class DataPipeline:
    """Resolve input and output paths from one project directory."""

    def __init__(self, project_root):
        root = Path(project_root).resolve()
        self.inputs = root / "inputs"
        self.outputs = root / "outputs"

    def run(self):
        """Regenerate all exports in dependency order."""
        self.outputs.mkdir(parents=True, exist_ok=True)
        steps = {
            "Y_Spreads_for_Analysis_Quarterly.csv": self.spreads,
            "X_Global_Fed_Assets_Quarterly.csv": self.fed_assets,
            "X_Oil_Price_Quarterly.csv": self.oil_prices,
            "X_VIX_Quarterly.csv": self.vix,
            "Z_Capital_Flow_Quarterly.csv": self.capital_flows,
            "Z_Forex_Reserves_Quarterly.csv": self.reserves,
            NBP_DAILY: self.polish_daily_rates,
            "Z_FX_Volatility_Quarterly.csv": self.fx_volatility,
            "Z_CPI_Growth_Quarterly.csv": self.cpi_growth,
            "Z_GDP_Growth_Quarterly.csv": self.gdp_growth,
            "Z_3M_Rates_Quarterly.csv": self.short_term_rates,
            "Z_Debt_to_GDP_Quarterly.csv": self.debt,
            "Z_Political_Risk_Quarterly.csv": self.political_risk,
            "Z_Event_Dummy_Quarterly.csv": self.political_events,
            "Z_Current_Account_Quarterly.csv": self.current_account,
            "Z_NPL_Ratio_Quarterly.csv": self.nonperforming_loans,
            BASE_PANEL: self.merge_panel,
            V1_PANEL: self.augment_v1,
            V2_PANEL: self.augment_v2,
            V3_PANEL: self.augment_v3,
        }
        shapes = {}
        for filename, transform in steps.items():
            frame = transform()
            frame.to_csv(
                self.outputs / filename, index=filename != NBP_DAILY, date_format="%Y-%m-%d"
            )
            shapes[filename] = {"Rows": len(frame), "Data columns": frame.shape[1]}
        return pd.DataFrame.from_dict(shapes, orient="index").rename_axis("Output")

    def read_panel(self, filename=BASE_PANEL):
        return pd.read_csv(self.outputs / filename, parse_dates=["observation_date"])

    @staticmethod
    def _dated_csv(path, date_column="observation_date"):
        return pd.read_csv(path, index_col=date_column, parse_dates=True)

    @staticmethod
    def _quarter_dates(labels):
        parts = pd.Index(labels).astype(str).str.extract(r"^(\d{4})-?Q([1-4])$")
        month = parts[1].map({"1": "01", "2": "04", "3": "07", "4": "10"})
        return pd.DatetimeIndex(pd.to_datetime(parts[0] + "-" + month + "-01"),
                                name="observation_date")

    @staticmethod
    def _quarter_index():
        return pd.date_range(
            "2007-01-01", "2024-12-31", freq="QS", name="observation_date"
        )

    @staticmethod
    def _available_countries(frame):
        return frame[[country for country in COUNTRIES if country in frame.columns]]

    def spreads(self):
        yields = self._dated_csv(self.inputs / "Y_Spreads_M_RAW.csv")
        spreads = yields.sub(yields["US"], axis=0)
        spreads["US"] = 0.0
        return spreads

    def fed_assets(self):
        return self._dated_csv(self.inputs / "X_FedAssets_M_RAW.csv").rename(
            columns={"WALCL": "Fed_Assets"}
        )

    def oil_prices(self):
        return self._dated_csv(self.inputs / "X_Oil_M_RAW.csv").rename(
            columns={"X_Oil_M_RAW": "Oil_Price"}
        )

    def vix(self):
        frame = pd.read_excel(self.inputs / "X_VIX_M_RAW.xlsx", engine="openpyxl")
        frame.columns = frame.columns.str.strip()
        frame = frame.rename(columns={"date": "Date", "DATE": "Date"})
        frame.index = self._quarter_dates(frame.pop("Date"))
        return frame

    def capital_flows(self):
        frame = pd.read_csv(self.inputs / "Z_CapitalFlow_Q_RAW.csv")
        frame["COUNTRY"] = frame["COUNTRY"].replace(IMF_COUNTRIES)
        quarters = [col for col in frame if "Q" in col]
        long = frame.melt(
            id_vars="COUNTRY", value_vars=quarters, var_name="Quarter", value_name="Value"
        )
        long["Value"] = pd.to_numeric(long["Value"], errors="coerce")
        wide = long.pivot_table(
            index="Quarter", columns="COUNTRY", values="Value", aggfunc="mean"
        ).sort_index()
        wide.index = self._quarter_dates(wide.index)
        return wide.reindex(columns=list(COUNTRIES))

    def reserves(self):
        return self._dated_csv(self.inputs / "Z_Forex_M_RAW.csv").reindex(
            columns=list(COUNTRIES)
        )

    def polish_daily_rates(self):
        files = sorted((self.inputs / "nbp").glob("archiwum_tab_a_*.csv"))
        if not files:
            raise FileNotFoundError(f"No NBP CSV archives in {self.inputs / 'nbp'}")
        archives = [
            pd.read_csv(file, header=None, skiprows=2, encoding="latin1")
            .iloc[:, [0, 2]].set_axis(["Date", "USD"], axis=1)
            for file in files
        ]
        daily = pd.concat(archives, ignore_index=True).dropna(subset=["Date", "USD"])
        daily["USD"] = pd.to_numeric(
            daily["USD"].astype(str).str.replace(",", ".", regex=False), errors="coerce"
        )
        dates = pd.to_datetime(daily["Date"], errors="coerce")
        numeric = pd.to_numeric(daily["Date"], errors="coerce")
        excel = pd.to_datetime(numeric[numeric < 50000], unit="D", origin="1899-12-30")
        compact = pd.to_datetime(numeric[numeric > 10000000], format="%Y%m%d", errors="coerce")
        daily["Date"] = dates.fillna(excel).fillna(compact)
        return daily.dropna(subset=["Date", "USD"]).sort_values("Date").reset_index(drop=True)

    def fx_volatility(self):
        poland = self._dated_csv(self.outputs / NBP_DAILY, "Date")
        poland.columns = ["PL"]
        fred = pd.read_csv(self.inputs / "Daily_FX_Rates_4_Countries.csv", na_values=".")
        fred = fred.set_index(fred.columns[0])
        fred.index = pd.to_datetime(fred.index)
        fred = fred.rename(columns={
            "DEXKOUS": "KR", "DEXJPUS": "JP", "DEXGBUS": "GB", "DEXSFUS": "ZA"
        })
        # Match pandas 2.2's original default padding before calculating daily returns.
        poland_vol = poland.ffill().pct_change(fill_method=None).mul(100).resample("QS").std()
        fred_vol = fred.ffill().pct_change(fill_method=None).mul(100).resample("QS").std()
        quarterly = pd.concat([fred_vol, poland_vol], axis=1).loc["2007-01-01":].copy()
        quarterly["US"] = 0.0
        return quarterly.reindex(columns=list(COUNTRIES)).rename_axis("observation_date")

    def cpi_growth(self):
        frame = pd.read_csv(self.inputs / "Z_CPI_M_RAW.csv", index_col="COUNTRY").T
        frame.index = self._quarter_dates(frame.index)
        frame = self._available_countries(frame.rename(columns=IMF_COUNTRIES))
        return frame.apply(pd.to_numeric, errors="coerce")

    def gdp_growth(self):
        frame = pd.read_csv(self.inputs / "Z_GDP_Q_RAW.csv")
        gdp = frame.loc[frame["TRANSACTION"].eq("B1GQ")]
        if gdp.empty:
            raise ValueError("The GDP file contains no B1GQ observations.")
        wide = gdp.groupby(["TIME_PERIOD", "REF_AREA"])["OBS_VALUE"].mean().unstack()
        wide.index = self._quarter_dates(wide.index)
        return self._available_countries(wide.rename(columns=ISO_CODES))

    def short_term_rates(self):
        return self._dated_csv(self.inputs / "Z_3MRate_M_RAW.csv").reindex(
            columns=list(COUNTRIES)
        )

    def _annual_to_quarterly(self, annual):
        annual.index = pd.to_datetime(annual.index, format="%Y")
        quarterly = annual.reindex(self._quarter_index()).ffill()
        return self._available_countries(quarterly.rename(columns=ISO_CODES))

    def debt(self):
        frame = pd.read_csv(self.inputs / "Z_Debt_A_RAW.csv")
        return self._annual_to_quarterly(frame.set_index("ISO")[frame.columns[5:-1]].T)

    def _world_bank_annual(self, filename, **read_options):
        frame = pd.read_csv(self.inputs / filename, index_col="Country Code", **read_options)
        years = [column for column in frame if "[YR" in column]
        return frame[years].set_axis([year.split()[0] for year in years], axis=1).T

    def political_risk(self):
        annual = self._world_bank_annual("Z_PoliticalRisk_A_RAW.csv")
        return self._annual_to_quarterly(annual)

    def political_events(self):
        events = pd.DataFrame(0, index=self._quarter_index(), columns=list(COUNTRIES))
        events.loc["2024-04-01", "ZA"] = 1  # South African general election
        events.loc["2024-07-01", "GB"] = 1  # UK general election
        events.loc["2024-10-01", "KR"] = 1  # South Korean martial law crisis
        events.loc["2024-10-01", "US"] = 1  # US presidential election
        events.loc["2024-10-01", "JP"] = 1  # Change of prime minister
        return events

    def current_account(self):
        frame = pd.read_csv(self.inputs / "Z_CurrentAccount_Q_RAW.csv", skiprows=2)
        frame["observation_date"] = pd.to_datetime(
            frame.pop("Category").str.replace(" 0:00", "", regex=False)
        )
        names = {**IMF_COUNTRIES, "Korea": "KR", "Poland": "PL"}
        return self._available_countries(frame.set_index("observation_date").rename(columns=names))

    def nonperforming_loans(self):
        annual = self._world_bank_annual("Z_NPL_A_RAW.csv", na_values="..")
        annual = annual.astype(float).interpolate(method="linear", axis=0)
        return self._annual_to_quarterly(annual).bfill()

    def merge_panel(self):
        local = [
            self._dated_csv(self.outputs / filename).stack().rename(name)
            for filename, name in LOCAL_SERIES.items()
        ]
        local_panel = pd.concat(local, axis=1).rename_axis(["observation_date", "Country"])
        global_frames = []
        for filename, name in GLOBAL_SERIES.items():
            frame = self._dated_csv(self.outputs / filename)
            global_frames.append(frame.rename(columns={frame.columns[0]: name}))
        global_panel = pd.concat(global_frames, axis=1)
        panel = local_panel.merge(
            global_panel, left_on="observation_date", right_index=True, how="left"
        )
        return panel.reorder_levels(PANEL_INDEX).sort_index()

    def augment_v1(self):
        frame = self.read_panel()
        frame["EM_Dummy"] = frame["Country"].isin(EMERGING).astype(int)
        frame["Crisis_Dummy"] = frame["VIX"].ge(25).astype(int)
        for shock in SHOCKS:
            frame[f"{shock}_x_EM"] = frame[shock] * frame["EM_Dummy"]
            frame[f"{shock}_x_Crisis"] = frame[shock] * frame["Crisis_Dummy"]
            frame[f"{shock}_x_EM_x_Crisis"] = frame[f"{shock}_x_EM"] * frame["Crisis_Dummy"]
        return frame.set_index(PANEL_INDEX).sort_index()

    def augment_v2(self):
        frame = self.read_panel()
        frame["Crisis_Dummy"] = frame["VIX"].ge(25).astype(int)
        for country in EMERGING:
            frame[f"{country}_Dummy"] = frame["Country"].eq(country).astype(int)
        for shock in SHOCKS:
            frame[f"{shock}_x_Crisis"] = frame[shock] * frame["Crisis_Dummy"]
            for country in EMERGING:
                frame[f"{shock}_x_{country}"] = frame[shock] * frame[f"{country}_Dummy"]
            for country in EMERGING:
                frame[f"{shock}_x_Crisis_x_{country}"] = (
                    frame[f"{shock}_x_Crisis"] * frame[f"{country}_Dummy"]
                )
        return frame.set_index(PANEL_INDEX).sort_index()

    def augment_v3(self):
        frame = self.read_panel(V1_PANEL)
        if "VIX_x_Crisis" not in frame:
            frame["VIX_x_Crisis"] = frame["VIX"] * frame["Crisis_Dummy"]
        for variable in ("Forex", "Current"):
            frame[f"VIX_x_Crisis_x_{variable}"] = frame["VIX_x_Crisis"] * frame[variable]
        return frame.set_index(PANEL_INDEX).sort_index()
