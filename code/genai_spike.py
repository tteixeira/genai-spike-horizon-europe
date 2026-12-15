"""Computations behind the tables and figures of "The GenAI Spike"."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

DATA = Path(__file__).resolve().parents[1] / "data"
ACTION_TYPES = ["RIA", "IA", "CSA"]
CALL_FILES = {"he": "he_calls.csv", "h2020": "h2020_calls.csv"}
FUNDED_TIERS = ["retained_portal", "funded_projects_cordis", "indicative_grants"]
CHATGPT_RELEASE = pd.Timestamp("2022-11-01")
GENAI_ERA_START = pd.Timestamp("2024-01-01")


def load_topics() -> pd.DataFrame:
    return pd.read_csv(DATA / "he_topics.csv", dtype={"deadline_year": "Int64"})


def ria_ia_csa(topics: pd.DataFrame) -> pd.DataFrame:
    return topics[topics["action_type"].isin(ACTION_TYPES)]


def with_proposal_data(topics: pd.DataFrame) -> pd.DataFrame:
    """RIA, IA and CSA topics whose number of proposals is published
    (zero included)."""
    selected = ria_ia_csa(topics)
    return selected[selected["proposals_submitted"].notna()]


def _proposals_grouped_by(topics: pd.DataFrame, keys):
    return with_proposal_data(topics).groupby(keys)["proposals_submitted"]


def competition_by_year(topics: pd.DataFrame) -> pd.DataFrame:
    """Table I: topics, proposals, mean and median proposals per topic,
    with the 95% confidence interval of the mean (t distribution)."""
    grouped = _proposals_grouped_by(topics, "deadline_year")
    table = pd.DataFrame(
        {
            "topics": grouped.size(),
            "proposals": grouped.sum(),
            "mean": grouped.mean(),
            "median": grouped.median(),
        }
    )
    half_width = (
        stats.t.ppf(0.975, table["topics"] - 1)
        * grouped.std(ddof=1).astype(float)
        / np.sqrt(table["topics"])
    )
    table["mean_ci_low"] = table["mean"] - half_width
    table["mean_ci_high"] = table["mean"] + half_width
    return table


def percentiles_by_year(topics: pd.DataFrame) -> pd.DataFrame:
    """Fig. 2: P25, P50, P75 and P90 of proposals per topic (linear
    interpolation, the pandas default)."""
    grouped = _proposals_grouped_by(topics, "deadline_year")
    return pd.DataFrame(
        {f"p{q}": grouped.quantile(q / 100) for q in (25, 50, 75, 90)}
    ).assign(topics=grouped.size())


def by_action_type(topics: pd.DataFrame) -> pd.DataFrame:
    """Fig. 3: mean, median and quartiles per deadline year and action type."""
    grouped = _proposals_grouped_by(topics, ["deadline_year", "action_type"])
    return pd.DataFrame(
        {
            "mean": grouped.mean(),
            "median": grouped.median(),
            "p25": grouped.quantile(0.25),
            "p75": grouped.quantile(0.75),
            "topics": grouped.size(),
        }
    )


def topics_with_funded_count(topics: pd.DataFrame, accept_zero_tier1: bool) -> pd.DataFrame:
    """Topics with at least one proposal, with their funded-project count,
    the tier it came from, success rate (%) and oversubscription ratio.

    The count comes from the first available of three tiers:
    (1) proposals retained for funding (Portal), (2) signed grants (CORDIS),
    (3) indicative number of grants. A tier is available when its value is
    above zero; with accept_zero_tier1, a published Tier-1 value of zero
    is also used. Topics with no available tier are left out."""
    selected = with_proposal_data(topics)
    selected = selected[selected["proposals_submitted"] > 0].copy()
    funded = pd.Series(pd.NA, index=selected.index, dtype="Float64")
    tier = pd.Series(pd.NA, index=selected.index, dtype="Int64")
    for number, column in reversed(list(enumerate(FUNDED_TIERS, start=1))):
        value = selected[column]
        usable = value.notna() if (number == 1 and accept_zero_tier1) else value > 0
        usable = usable.fillna(False)
        funded = funded.mask(usable, value)
        tier = tier.mask(usable, number)
    selected["funded"] = funded
    selected["tier"] = tier
    selected = selected[selected["tier"].notna()]
    selected["success_rate"] = selected["funded"] / selected["proposals_submitted"] * 100
    selected["oversubscription"] = selected["proposals_submitted"] / selected["funded"]
    return selected


def success_by_year(topics: pd.DataFrame) -> pd.DataFrame:
    """Fig. 4: topic-level success rate (%) and oversubscription ratio."""
    funded = topics_with_funded_count(topics, accept_zero_tier1=False)
    grouped = funded.groupby("deadline_year")
    return pd.DataFrame(
        {
            "topics": grouped.size(),
            "mean_success": grouped["success_rate"].mean(),
            "median_success": grouped["success_rate"].median(),
            "mean_oversubscription": grouped["oversubscription"].mean(),
            "median_oversubscription": grouped["oversubscription"].median(),
            "tier1_share": grouped["tier"].apply(lambda t: (t == 1).mean()),
        }
    ).astype(float).assign(topics=lambda d: d["topics"].astype(int))


def tier1_sensitivity(topics: pd.DataFrame) -> pd.DataFrame:
    """Sensitivity check of Section IV.C: mean success rate of Tier-1 and
    Tier-2 topics, keeping published Tier-1 zeros and leaving out success
    rates above 100% (more funded projects than proposals)."""
    funded = topics_with_funded_count(topics, accept_zero_tier1=True)
    funded = funded[funded["success_rate"] <= 100]
    by_tier = funded.groupby(["deadline_year", "tier"])["success_rate"]
    table = pd.DataFrame({"topics": by_tier.size(), "success": by_tier.mean()})
    table = table.unstack("tier")
    return pd.DataFrame(
        {
            "tier1_topics": table[("topics", 1)],
            "tier1_success": table[("success", 1)],
            "tier2_topics": table[("topics", 2)],
            "tier2_success": table[("success", 2)],
        }
    )


def era(deadline: pd.Timestamp) -> str:
    """Era relative to the ChatGPT release: Pre-GPT (before Nov 2022),
    Early (Nov 2022 to Dec 2023) or GenAI (2024 onwards)."""
    if pd.isna(deadline):
        raise ValueError("a topic without a deadline has no era")
    if deadline < CHATGPT_RELEASE:
        return "Pre-GPT"
    if deadline < GENAI_ERA_START:
        return "Early"
    return "GenAI"


def most_competitive(topics: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Table II: the RIA, IA and CSA topics with most proposals."""
    top = with_proposal_data(topics).nlargest(n, "proposals_submitted").copy()
    top["era"] = pd.to_datetime(top["deadline_date"]).map(era)
    return top.reset_index(drop=True)


def load_calls(programme: str) -> pd.DataFrame:
    """Call-level evaluation statistics: programme is "he" or "h2020"."""
    return pd.read_csv(DATA / CALL_FILES[programme], dtype={"call_deadline_year": "Int64"})


def call_level_summary(calls: pd.DataFrame) -> dict:
    eligible = int(calls["eligible_proposals"].sum())
    retained = int(calls["retained_proposals"].sum())
    return {
        "calls": len(calls),
        "eligible": eligible,
        "retained": retained,
        "success_rate": retained / eligible * 100,
    }


def h2020_medians(calls: pd.DataFrame, first: int = 2016, last: int = 2020) -> pd.DataFrame:
    """Fig. 5: median eligible proposals per H2020 call, by deadline year."""
    years = calls[calls["call_deadline_year"].between(first, last)]
    grouped = years.groupby("call_deadline_year")["eligible_proposals"]
    return pd.DataFrame({"calls": grouped.size(), "median": grouped.median()})


def trend_slope(medians: pd.DataFrame) -> float:
    """Least-squares slope of the yearly medians (proposals per year)."""
    x = medians.index.astype(float).to_series(index=medians.index)
    y = medians["median"]
    return float(((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum())
