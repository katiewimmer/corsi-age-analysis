"""
Step 2b - Corsi & line-role analysis (Question 2).

Fact-checks the claim that bottom-six ("third/fourth line") play and Corsi are
tied to winning. Builds:

* per-(year, age, line-role) player counts for the bubble plot,
* average bottom-six Corsi per season,
* per-(year, team) average bottom-six Corsi, joined to team records, and
* the win% vs. bottom-six-Corsi relationship (correlation + linear fit).

"Bottom-six" is defined by average ice time in ``build_dataset.add_line_role``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import build_dataset, config


def player_counts_by_age_role(df_corsi: pd.DataFrame) -> pd.DataFrame:
    """Count players per (Year, Age, line role) — drives the bubble plot."""
    df = df_corsi.copy()
    df["Year"] = df["Year"].astype(int)
    return (
        df.groupby(["Year", "Age", "last_line"])
        .size()
        .reset_index(name="n_players")
    )


def last_line_corsi_by_year(df_corsi_subset: pd.DataFrame) -> pd.DataFrame:
    """Average Corsi (CF%) of bottom-six players per season."""
    df_last = df_corsi_subset[df_corsi_subset["last_line"] == 1]
    return (
        df_last.groupby("Year", as_index=False)["CF%"]
        .mean()
        .rename(columns={"CF%": "average_corsi"})
    )


def team_last_line_corsi(df_corsi_subset: pd.DataFrame) -> pd.DataFrame:
    """Average bottom-six Corsi per (Year, Team)."""
    df_last = df_corsi_subset[df_corsi_subset["last_line"] == 1]
    return (
        df_last.groupby(["Year", "Team"], as_index=False)["CF%"]
        .mean()
        .rename(columns={"CF%": "average_last_line_corsi"})
    )


def load_all_records() -> pd.DataFrame:
    """Load and stack every season's team standings."""
    frames = [build_dataset.load_team_records(y) for y in config.records_years()]
    return pd.concat(frames, ignore_index=True)


def team_corsi_with_records(df_corsi_subset: pd.DataFrame) -> pd.DataFrame:
    """Join per-team bottom-six Corsi to team win/loss records and add win%."""
    team_cf = team_last_line_corsi(df_corsi_subset)
    records = load_all_records()

    merged = team_cf.merge(records, on=["Year", "Team"], how="left")
    merged["L"] = pd.to_numeric(merged["L"], errors="coerce")
    merged["W"] = pd.to_numeric(merged["W"], errors="coerce")
    merged["win_pct"] = merged["W"] / (merged["W"] + merged["L"])
    return merged


def win_pct_vs_corsi(df_corsi_subset: pd.DataFrame):
    """Return (clean_df, correlation, slope, intercept) for win% vs. Corsi.

    Rows with missing/infinite values are dropped before fitting a simple
    least-squares line.
    """
    merged = team_corsi_with_records(df_corsi_subset)
    corr = float(
        merged[["average_last_line_corsi", "win_pct"]].corr().iloc[0, 1]
    )

    clean = merged.replace([np.inf, -np.inf], np.nan).dropna(
        subset=["average_last_line_corsi", "win_pct"]
    )
    x = clean["average_last_line_corsi"].to_numpy()
    y = clean["win_pct"].to_numpy()
    slope, intercept = np.polyfit(x, y, 1)
    return clean, corr, float(slope), float(intercept)
