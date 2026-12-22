"""Regression models and multicollinearity diagnostics in notebook order."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import statsmodels.api as sm
from linearmodels.panel import PanelOLS, PooledOLS, RandomEffects, compare
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.outliers_influence import variance_inflation_factor

from .pipeline import ADVANCED, EMERGING, PANEL_INDEX, SHOCKS, V1_PANEL, V2_PANEL, V3_PANEL


V1_UNSCALED = ["Event_Dummy", "EM_Dummy", "Crisis_Dummy"] + [
    f"{shock}_x_{term}" for shock in SHOCKS for term in ("EM", "Crisis", "EM_x_Crisis")
]
V2_UNSCALED = ["Event_Dummy", "Crisis_Dummy", "KR_Dummy", "ZA_Dummy", "PL_Dummy"] + [
    f"{shock}_x_{term}" for shock in SHOCKS
    for term in ("Crisis", *EMERGING, *(f"Crisis_x_{country}" for country in EMERGING))
]
V3_INHERITED = [
    "EM_Dummy", "VIX_x_EM", "VIX_x_EM_x_Crisis",
    "Oil_x_EM", "Oil_x_Crisis", "Oil_x_EM_x_Crisis",
    "Fed_x_EM", "Fed_x_Crisis", "Fed_x_EM_x_Crisis",
]
V3_UNSCALED = [
    "Event_Dummy", "Crisis_Dummy", "VIX_x_Crisis", "VIX_x_Crisis_x_Forex",
    "VIX_x_Crisis_x_Current",
]
HISTORICAL_PERIODS = {
    "Period_GFC": ("2008-07-01", "2009-06-30"),
    "Period_COVID": ("2020-01-01", "2020-06-30"),
    "Period_Hike": ("2022-01-01", "2023-12-31"),
}
PERIODS = list(HISTORICAL_PERIODS)
GROUP_CONTROLS = ["GDP", "CPI", "Current", "Capital", "FX", "NPL", "3M", "Political"]
GROUP_LEVEL = ["GDP", "Forex", *GROUP_CONTROLS[1:], *SHOCKS]
GROUP_GROWTH = ["GDP", "Forex_Growth", *GROUP_CONTROLS[1:], *SHOCKS]
GROUP_HISTORY = [*GROUP_CONTROLS, *SHOCKS]
COUNTRY_FUNDAMENTALS = ["GDP", "CPI", "Forex", "FX", "Capital"]
RISK_BUCKETS = ["Risk_Caution", "Risk_Fear", "Risk_Extreme"]
COUNTRY_SPECS = {
    "full": [
        "VIX", "Crisis_Dummy", "VIX_x_Crisis", "Oil", "Fed", "GDP", "CPI",
        "Current", "Capital", "Forex", "FX", "Political", "NPL", "3M", "Event_Dummy",
    ],
    "baseline": [*SHOCKS, *COUNTRY_FUNDAMENTALS],
    "crisis": ["VIX", "VIX_x_Crisis", "Crisis_Dummy", "Oil", "Fed", *COUNTRY_FUNDAMENTALS],
    "history": [*PERIODS, *SHOCKS, *COUNTRY_FUNDAMENTALS],
    "risk": [*RISK_BUCKETS, "Oil", "Fed", *COUNTRY_FUNDAMENTALS],
}
PANEL_COMPARISON = {
    "1. Pooled OLS": "pooled",
    "2. Fixed Effects (FE)": "fixed",
    "3. Random Effects (RE)": "random",
}


def _vif(design, *, include_constant=False, on_error=None):
    values = design.to_numpy(dtype=float)
    scores = {}
    for i, variable in enumerate(design.columns):
        if variable == "const" and not include_constant:
            continue
        try:
            scores[variable] = variance_inflation_factor(values, i)
        except (ValueError, np.linalg.LinAlgError):
            if on_error is None:
                raise
            scores[variable] = on_error
    return pd.Series(scores, name="VIF", dtype=float)


def _fixed_effects(outcome, design):
    model = PanelOLS(
        outcome, design, entity_effects=True, time_effects=False, drop_absorbed=True
    )
    return model.fit(cov_type="clustered", cluster_entity=True)


def _with_periods(frame):
    frame = frame.copy()
    for variable, (start, end) in HISTORICAL_PERIODS.items():
        frame[variable] = frame["observation_date"].between(start, end).astype(int)
    return frame


def _stars(p_value):
    if p_value < 0.01:
        return "***"
    if p_value < 0.05:
        return "**"
    if p_value < 0.10:
        return "*"
    return ""


def _prioritize(frame, priority):
    order = [variable for variable in priority if variable in frame.index]
    return frame.reindex(order + [variable for variable in frame.index if variable not in order])


class RegressionAnalysis:
    """Reuse the model inputs across diagnostics, regression fits, and reports."""

    def __init__(self, pipeline):
        self.base = pipeline.read_panel()
        self.v1 = pipeline.read_panel(V1_PANEL).set_index(PANEL_INDEX)
        self.v2 = pipeline.read_panel(V2_PANEL).set_index(PANEL_INDEX)
        self.v3 = pipeline.read_panel(V3_PANEL).set_index(PANEL_INDEX)

    @staticmethod
    def _scale(frame, excluded):
        scaled = frame.copy()
        continuous = [column for column in frame if column not in excluded]
        scaled[continuous] = StandardScaler().fit_transform(frame[continuous])
        return scaled

    def panel_diagnostics(self, version, *, exclude_debt=False):
        """Return the original VIF table and the heatmap data for V1 and V2."""
        if version == 1:
            # The second V1 diagnostic drops Debt after selecting complete cases.
            frame, excluded = self.v1.dropna(), V1_UNSCALED
            if exclude_debt:
                frame = frame.drop(columns="Debt")
        elif version == 2:
            frame, excluded = self.v2.drop(columns="Debt").dropna(), V2_UNSCALED
        elif version == 3:
            frame, excluded = self.v3.drop(columns="Debt").dropna(), V3_INHERITED + V3_UNSCALED
        else:
            raise ValueError("Panel diagnostics require version 1, 2, or 3.")

        explanatory = self._scale(frame.drop(columns="Spreads"), excluded)
        continuous = [column for column in explanatory if column not in excluded]
        explanatory = explanatory[continuous + excluded]
        if version == 3:
            explanatory = explanatory.drop(columns=V3_INHERITED)
            correlation = None
        else:
            correlation = explanatory.join(frame["Spreads"]).corr()
        scores = _vif(sm.add_constant(explanatory, prepend=True)).sort_values(ascending=False)
        return scores.rename_axis("Variable").to_frame(), correlation

    def fit_panel(self, version):
        if version == 1:
            frame, excluded = self.v1, V1_UNSCALED
        elif version == 2:
            frame, excluded = self.v2, V2_UNSCALED
        elif version == 3:
            frame, excluded = self.v3.drop(columns=V3_INHERITED), V3_UNSCALED
        else:
            raise ValueError("Panel estimation requires version 1, 2, or 3.")

        sample = frame.drop(columns="Debt", errors="ignore").dropna().sort_index()
        outcome = sample["Spreads"]
        design = sm.add_constant(self._scale(sample.drop(columns="Spreads"), excluded), prepend=True)
        fits = {}
        if version != 3:
            fits["pooled"] = PooledOLS(outcome, design).fit(cov_type="clustered", cluster_entity=True)
        fits["fixed"] = _fixed_effects(outcome, design)
        if version != 3:
            fits["random"] = RandomEffects(outcome, design).fit(cov_type="clustered", cluster_entity=True)
        return fits

    @staticmethod
    def _groups(frame):
        return (frame.loc[frame["Country"].isin(ADVANCED)], frame.loc[frame["Country"].isin(EMERGING)])

    @staticmethod
    def _reserve_growth(frame, multiplier):
        frame = frame.copy()
        # The supplied quarterly data are complete. Padding also preserves the
        # original behavior when an earlier reserves observation is missing.
        reserves = frame.groupby("Country")["Forex"].ffill()
        frame["Forex_Growth"] = reserves.groupby(frame["Country"]).pct_change(fill_method=None) * multiplier
        return frame.dropna()

    def _v4_samples(self, specification):
        # V4 followed the V3 estimation cell and used its unmodified V3 input.
        frame = self.v3.reset_index()
        if specification == "extreme":
            frame = frame.dropna().copy()
            frame["VIX_Extreme"] = frame["VIX"].ge(30).astype(int)
            frame["VIX_x_Extreme"] = frame["VIX"] * frame["VIX_Extreme"]
            # This specification used fractional growth before splitting both groups.
            return self._groups(self._reserve_growth(frame, 1))
        if specification == "history":
            frame = _with_periods(frame)
        advanced, emerging = self._groups(frame)
        if specification == "levels":
            return advanced, emerging
        emerging = emerging.sort_values(PANEL_INDEX)
        return advanced, self._reserve_growth(emerging, 100)

    @staticmethod
    def _group_vif(frame, variables, *, coerce=False, on_error=None):
        present = [variable for variable in variables if variable in frame]
        design = frame[present]
        if coerce:
            design = design.apply(pd.to_numeric, errors="coerce").dropna()
        return _vif(sm.add_constant(design).dropna(), on_error=on_error)

    def group_diagnostics(self, specification):
        advanced, emerging = self._v4_samples(specification)
        if specification == "growth":
            order = ["Forex_Growth", "GDP", *GROUP_CONTROLS[1:], *SHOCKS]
            return self._group_vif(emerging, order).sort_values(ascending=False).to_frame()
        if specification == "levels":
            left = self._group_vif(advanced, GROUP_LEVEL, on_error=np.inf)
            right = self._group_vif(emerging, GROUP_LEVEL, on_error=np.inf)
        elif specification == "history":
            terms = GROUP_HISTORY + PERIODS
            left = self._group_vif(advanced, terms + ["Forex"], on_error=9999.99)
            right = self._group_vif(emerging, terms + ["Forex_Growth"], on_error=9999.99)
        elif specification == "extreme":
            # The original diagnostic lists period dummies if present in its input.
            terms = GROUP_CONTROLS + ["Oil", "Fed", *PERIODS, "VIX", "VIX_Extreme", "VIX_x_Extreme"]
            left = self._group_vif(advanced, terms + ["Forex"], coerce=True, on_error=0)
            right = self._group_vif(emerging, terms + ["Forex_Growth"], coerce=True, on_error=0)
            table = pd.concat([left.rename("VIF (AE)"), right.rename("VIF (EM)")], axis=1)
            return table.reindex(sorted(
                table.index, key=lambda name: (0 if "VIX" in name else 1 if "Forex" in name else 2, name)
            ))
        else:
            raise ValueError(f"Unknown group diagnostic {specification!r}")
        table = pd.concat([left.rename("VIF (AE)"), right.rename("VIF (EM)")], axis=1)
        return table.sort_values("VIF (EM)", ascending=False)

    def fit_groups(self, specification):
        if specification == "growth":
            advanced_vars, emerging_vars = GROUP_LEVEL, GROUP_GROWTH
        elif specification == "history":
            terms = GROUP_HISTORY + ["Event_Dummy", *PERIODS]
            advanced_vars, emerging_vars = terms + ["Forex"], terms + ["Forex_Growth"]
        elif specification == "extreme":
            terms = [
                "VIX", "VIX_Extreme", "VIX_x_Extreme", "Oil", "Fed", "GDP", "CPI",
                "Current", "Capital", "FX", "Political", "NPL", "3M", "Event_Dummy",
            ]
            advanced_vars, emerging_vars = terms + ["Forex"], terms + ["Forex_Growth"]
        else:
            raise ValueError(f"Unknown group model {specification!r}")

        fits = {}
        for label, frame, variables in zip(
            ("AE", "EM"), self._v4_samples(specification), (advanced_vars, emerging_vars)
        ):
            sample = frame.set_index(PANEL_INDEX).sort_index()
            design = sm.add_constant(sample[variables], prepend=True)
            fits[label] = _fixed_effects(sample["Spreads"], design)
        return fits

    def _country_samples(self, specification):
        frame = self.base.drop(columns="Debt").dropna().copy()
        if specification in {"full", "crisis"}:
            frame["Crisis_Dummy"] = frame["VIX"].ge(25).astype(int)
            frame["VIX_x_Crisis"] = frame["VIX"] * frame["Crisis_Dummy"]
        elif specification == "history":
            frame = _with_periods(frame)
        elif specification == "risk":
            frame["Risk_Caution"] = frame["VIX"].between(20, 30, inclusive="left").astype(int)
            frame["Risk_Fear"] = frame["VIX"].between(30, 40, inclusive="left").astype(int)
            frame["Risk_Extreme"] = frame["VIX"].ge(40).astype(int)
        for country in ADVANCED + EMERGING:
            yield country, frame.loc[frame["Country"].eq(country)].set_index("observation_date").sort_index()

    def country_diagnostics(self, specification):
        variables = COUNTRY_SPECS[specification]
        scores = {}
        for country, sample in self._country_samples(specification):
            if specification != "full" or country in EMERGING:
                design = sm.add_constant(sample[variables]).dropna()
                scores[country] = _vif(design, include_constant=specification == "full")
        return pd.DataFrame(scores).rename_axis("Variable")

    def fit_countries(self, specification):
        variables = COUNTRY_SPECS[specification]
        fits = {}
        for country, sample in self._country_samples(specification):
            design = sm.add_constant(sample[variables])
            fits[country] = sm.OLS(sample["Spreads"], design).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
        return fits


class RegressionReport:
    """Format reusable results as the tables and figures shown in the notebook."""

    @staticmethod
    def heatmap(correlation, title, *, size=(24, 20), font_scale=0.7):
        with sns.plotting_context(font_scale=font_scale):
            figure, axes = plt.subplots(figsize=size)
            sns.heatmap(
                correlation, annot=True, cmap="coolwarm", fmt=".1f", linewidths=0.5, ax=axes
            )
            axes.set_title(title, fontsize=16)
            figure.tight_layout()
            plt.show()

    @staticmethod
    def compare_panel(fits):
        return compare(
            {label: fits[key] for label, key in PANEL_COMPARISON.items()},
            stars=True, precision="std_errors",
        )

    @staticmethod
    def fixed_effects_parameters(result):
        table = pd.DataFrame({
            "Parameter": result.params,
            "Std. Err.": result.std_errors,
            "T-stat": result.tstats,
            "P-value": result.pvalues,
        })
        table["Parameter_with_Stars"] = table["Parameter"].round(4).astype(str) + table["P-value"].map(_stars)
        return table.sort_values("P-value")

    @staticmethod
    def group_parameters(fits, priority):
        columns = {}
        for group, result in fits.items():
            columns[f"{group} Coeff"] = result.params.map("{:.4f}".format)
            columns[f"{group} P-val"] = result.pvalues.map("{:.5f}".format) + result.pvalues.map(_stars)
        table = pd.DataFrame(columns).fillna("-").rename_axis("Variable")
        return _prioritize(table, priority)

    @staticmethod
    def country_parameters(fits, priority, *, countries=ADVANCED + EMERGING,
                           details=False, stars_on_pvalues=False, include_r2=False):
        columns = {}
        for country in countries:
            result = fits[country]
            coefficients = result.params.map("{:.4f}".format)
            stars = result.pvalues.map(_stars)
            if details:
                columns[f"{country} Coeff"] = coefficients if stars_on_pvalues else coefficients + stars
                pvalues = result.pvalues.map("{:.5f}".format)
                columns[f"{country} P-val"] = pvalues + stars if stars_on_pvalues else pvalues
            else:
                columns[country] = coefficients + stars
        table = _prioritize(pd.DataFrame(columns), priority)
        if include_r2:
            table.loc["R-squared"] = [f"{fits[country].rsquared:.4f}" for country in countries]
        return table.rename_axis("Variable")
