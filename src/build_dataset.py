"""
Step 1 - Build the analysis datasets from raw hockey-reference files.

Reads the per-season CSVs in ``data/raw/`` and produces the two datasets every
downstream analysis uses:

* ``df_all`` - regular + advanced stats merged on player and year, goalies and
  league-average footer rows removed. Spans the advanced-stats era (2008+),
  since the merge is an inner join on the advanced table.
* ``df_all_reg`` - regular stats only, spanning 2000+ (used for the age and
  experience analysis, which does not need Corsi).
* ``df_all_corsi_subset`` - the per-skater Corsi table with each player tagged
  as top-six vs. bottom-six ("last line") based on average ice time.

Raw files come straight from https://www.hockey-reference.com/ . Each player
has a unique ``-9999`` identifier column, which makes the regular/advanced
join reliable even across players with identical names.

Usage
-----
    python -m src.build_dataset        # writes data/df_all.csv and the corsi subset
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


# ---------------------------------------------------------------------------
# Raw loaders
# ---------------------------------------------------------------------------
def load_regular_season(year: int) -> pd.DataFrame:
    """Load one season's regular (basic) stats, keeping the configured columns."""
    path = config.RAW_DIR / f"{year}_season_reg.csv"
    df = pd.read_csv(path, header=config.RAW_HEADER_ROW)
    return df[config.KEEP_REG]


def load_advanced_season(year: int) -> pd.DataFrame:
    """Load one season's advanced (Corsi) stats, keeping the configured columns."""
    path = config.RAW_DIR / f"{year}_season_adv.csv"
    df = pd.read_csv(path, header=config.RAW_HEADER_ROW)
    return df[config.KEEP_ADV]


def load_team_records(year: int) -> pd.DataFrame:
    """Load one season's team standings (wins, losses, average age).

    The standings file has its real header on the second row, full team names
    in column 2, and a "League Average" footer row that is dropped.
    """
    path = config.RAW_DIR / f"{year}_records.csv"
    raw = pd.read_csv(path, header=None)

    header = raw.iloc[1].copy()
    if pd.isna(header[1]):
        header[1] = "Team"  # the team-name column is unlabeled in the raw file

    rec = raw.iloc[2:].copy()
    rec.columns = header
    rec = rec[rec["Rk"].notna()]
    rec = rec[rec["Rk"] != "League Average"]

    rec["Team_full"] = rec["Team"].astype(str).str.replace("*", "", regex=False).str.strip()
    rec["Team"] = rec["Team_full"].map(config.TEAM_NAME_TO_ABBREV)
    rec = rec[rec["Team"].notna()]

    rec_year = rec[config.KEEP_RECORDS].copy()
    rec_year["Year"] = year
    return rec_year


# ---------------------------------------------------------------------------
# Combine + clean
# ---------------------------------------------------------------------------
def build_regular_all() -> pd.DataFrame:
    """Concatenate every regular season into one frame with a Year column."""
    frames = []
    for year in config.reg_years():
        df = load_regular_season(year)
        df.insert(0, "Year", year)
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def build_advanced_all() -> pd.DataFrame:
    """Concatenate every advanced season into one frame with a Year column."""
    frames = []
    for year in config.adv_years():
        df = load_advanced_season(year)
        df.insert(0, "Year", year)
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def remove_goalies_and_footers(df_reg: pd.DataFrame, df_all: pd.DataFrame):
    """Drop goaltenders and the per-season 'League Average' footer rows.

    Goalies can't contribute to Corsi and their age isn't relevant to the
    commentary being fact-checked. The league-average rows are identifiable by
    a missing Age, so filtering on Age removes them cleanly.
    """
    df_reg = df_reg[df_reg["Pos"] != "G"].copy()
    df_all = df_all[df_all["Pos"] != "G"].copy()
    df_reg = df_reg[df_reg["Age"].notna()].copy()
    df_all = df_all[df_all["Age"].notna()].copy()
    return df_reg, df_all


def toi_to_minutes(toi) -> float:
    """Convert a 'MM:SS' time-on-ice string to total minutes as a float."""
    if pd.isna(toi):
        return np.nan
    parts = str(toi).split(":")
    if len(parts) != 2:
        return np.nan
    return int(parts[0]) + int(parts[1]) / 60.0


def add_line_role(df_all: pd.DataFrame) -> pd.DataFrame:
    """Tag each skater as bottom-six ('last line') from average ice time.

    Average TOI per game below the threshold (default 10 min) marks a player as
    a third/fourth-line skater. Players are required to have played at least
    ``MIN_GAMES_CORSI`` games so the average is meaningful.
    """
    df = df_all[~df_all["Team"].isin(config.MULTI_TEAM_CODES)].copy()
    df["avg_toi"] = df["TOI"].apply(toi_to_minutes) / df["GP"]
    df["last_line"] = (df["avg_toi"] < config.LAST_LINE_TOI_THRESHOLD).astype(int)
    df = df.loc[df["GP"] >= config.MIN_GAMES_CORSI].copy()
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
    df["Year"] = df["Year"].astype(int)
    return df


def build_corsi_subset(df_corsi: pd.DataFrame) -> pd.DataFrame:
    """Slim the line-role frame to the columns used by the Corsi analysis."""
    return df_corsi.loc[
        df_corsi["GP"] >= config.MIN_GAMES_PLAYED,
        ["Year", "Player", "Age", "Team", "GP", "TOI", "CF%", "CF% rel", "avg_toi", "last_line"],
    ].copy()


def build_all(save: bool = True):
    """Run the full build and (optionally) cache the two derived CSVs.

    Returns ``(df_all_reg, df_all, df_all_corsi_subset)``.
    """
    print("Loading regular-season files...")
    df_all_reg = build_regular_all()
    print(f"  regular rows: {len(df_all_reg):,} ({config.REG_START}-{config.REG_END})")

    print("Loading advanced-season files...")
    df_all_adv = build_advanced_all()
    print(f"  advanced rows: {len(df_all_adv):,} ({config.ADV_START}-{config.ADV_END})")

    print("Merging regular + advanced on player id and year...")
    df_all = pd.merge(df_all_reg, df_all_adv, on=["-9999", "Year"], how="inner")

    print("Removing goalies and league-average rows...")
    df_all_reg, df_all = remove_goalies_and_footers(df_all_reg, df_all)
    print(f"  df_all_reg: {len(df_all_reg):,} rows | df_all: {len(df_all):,} rows")

    print("Classifying line role from average ice time...")
    df_corsi = add_line_role(df_all)
    df_corsi_subset = build_corsi_subset(df_corsi)
    counts = df_corsi["last_line"].value_counts()
    print(f"  top-six: {counts.get(0, 0):,} | bottom-six: {counts.get(1, 0):,}")

    if save:
        df_all.to_csv(config.DF_ALL_PATH, index=False)
        df_corsi_subset.to_csv(config.CORSI_SUBSET_PATH, index=False)
        print(f"\nWrote {config.DF_ALL_PATH}")
        print(f"Wrote {config.CORSI_SUBSET_PATH}")

    return df_all_reg, df_all, df_corsi_subset


if __name__ == "__main__":
    build_all(save=True)
