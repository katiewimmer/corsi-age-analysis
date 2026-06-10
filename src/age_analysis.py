"""
Step 2a - Age & experience analysis (Question 1).

Fact-checks the claim that the NHL has "gotten so young so fast." Builds the
season-level age summary, the experience trend, and the supporting statistics:

* ``age_by_year`` - average/median skater age and player count per season.
* ``experience_by_year`` - average years of NHL experience per season.
* ``age_experience_correlation`` - sanity check that the two move together.

Players must reach ``MIN_GAMES_PLAYED`` games in a season to count, which keeps
brief call-ups from skewing the averages. Mid-season trades produce multiple
rows per player-year on hockey-reference; these are collapsed by taking the
mean age and summing games played.
"""

from __future__ import annotations

import pandas as pd

from . import config


def collapse_traded_players(df_all_reg: pd.DataFrame) -> pd.DataFrame:
    """One row per (Year, Player): mean age, summed games played.

    A player traded mid-season appears as a combined-total row plus one row per
    team. Grouping and aggregating here removes that duplication for the
    age/experience views.
    """
    df = df_all_reg.copy()
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
    df["GP"] = pd.to_numeric(df["GP"], errors="coerce")
    return df.groupby(["Year", "Player"], as_index=False).agg(
        Age=("Age", "mean"),
        GP=("GP", "sum"),
    )


def eligible_players(df_ages: pd.DataFrame) -> pd.DataFrame:
    """Keep only players who reached the minimum games-played threshold."""
    return df_ages[df_ages["GP"] >= config.MIN_GAMES_PLAYED].copy()


def age_by_year(df_all_reg: pd.DataFrame) -> pd.DataFrame:
    """Average age, median age, and player count per season (GP >= threshold)."""
    elig = eligible_players(collapse_traded_players(df_all_reg))
    return (
        elig.groupby("Year")
        .agg(
            avg_age=("Age", "mean"),
            median_age=("Age", "median"),
            n_players=("Age", "size"),
        )
        .reset_index()
        .sort_values("Year")
    )


def experience_by_year(df_all_reg: pd.DataFrame) -> pd.DataFrame:
    """Average years of NHL experience per season.

    Experience is each player's cumulative count of prior eligible seasons.
    Because the data starts in 2000, experience is left-censored before then,
    so it is only reported from ``EXPERIENCE_MIN_YEAR`` onward.
    """
    df = eligible_players(collapse_traded_players(df_all_reg))
    df = df.sort_values(["Player", "Year"])
    df["Years_Experience"] = df.groupby("Player").cumcount()
    df.loc[df["Year"] < config.EXPERIENCE_MIN_YEAR, "Years_Experience"] = pd.NA

    return (
        df[df["Year"].between(config.EXPERIENCE_MIN_YEAR, config.REG_END)]
        .groupby("Year")["Years_Experience"]
        .mean()
        .reset_index(name="avg_experience")
    )


def age_experience_correlation(df_all_reg: pd.DataFrame) -> float:
    """Correlation between age and experience over the experience window."""
    df = eligible_players(collapse_traded_players(df_all_reg))
    df = df.sort_values(["Player", "Year"])
    df["Years_Experience"] = df.groupby("Player").cumcount()
    window = df[df["Year"].between(config.EXPERIENCE_MIN_YEAR, config.REG_END)]
    return float(window[["Age", "Years_Experience"]].corr().loc["Age", "Years_Experience"])


def age_distributions(df_all_reg: pd.DataFrame, current_year: int = config.REG_END):
    """Return (historical_ages, current_ages) for the distribution comparison.

    Historical is every eligible season before ``current_year``; current is
    ``current_year`` alone.
    """
    elig = eligible_players(collapse_traded_players(df_all_reg))
    elig["Age"] = pd.to_numeric(elig["Age"], errors="coerce")
    historical = elig[(elig["Year"] >= config.REG_START) & (elig["Year"] < current_year)]["Age"]
    current = elig[elig["Year"] == current_year]["Age"]
    return historical, current
