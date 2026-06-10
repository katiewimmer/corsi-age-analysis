"""
Project-wide configuration and constants.

Paths are resolved relative to the repository root so the project runs
identically on any machine after a ``git clone``. This module also centralizes
the season ranges, the column subsets pulled from each raw file, and the
analysis thresholds used throughout the project.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
# config.py lives in <repo>/src, so the repo root is one level up.
REPO_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = REPO_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"            # one CSV per season per table (hockey-reference)
FIGURES_DIR = REPO_ROOT / "figures"

# Derived data products (rebuilt by src/build_dataset.py)
DF_ALL_PATH = DATA_DIR / "df_all.csv"                       # merged reg + adv, skaters only
CORSI_SUBSET_PATH = DATA_DIR / "df_all_corsi_subset.csv"    # corsi + line-role classification

for _d in (RAW_DIR, FIGURES_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Seasons
# ---------------------------------------------------------------------------
# Seasons are labeled by their later year: the 2024-25 season is "2025".
# 2005 is skipped entirely (NHL lockout — no season was played).
# Corsi/advanced stats only exist from 2008 onward (the metric was introduced
# for the 2007-08 season).
REG_START, REG_END = 2000, 2026     # regular-stats range (inclusive)
ADV_START, ADV_END = 2008, 2026     # advanced-stats range (inclusive)
RECORDS_START, RECORDS_END = 2008, 2026  # team standings range (inclusive)
LOCKOUT_YEAR = 2005

# Raw files are read with the *real* header on the second row of the file.
RAW_HEADER_ROW = 1

# Columns kept from each raw table.
KEEP_REG = [
    "Player", "Age", "Team", "Pos", "GP", "G", "A", "PTS", "+/-",
    "PPG", "SHG", "GWG", "SH", "SOG", "SPCT", "TOI", "Awards", "-9999",
]
KEEP_ADV = ["CF", "CA", "CF%", "CF% rel", "-9999"]
KEEP_RECORDS = ["Team", "AvAge", "W", "L"]

# ---------------------------------------------------------------------------
# Analysis thresholds
# ---------------------------------------------------------------------------
# Players must reach this many games in a season to count (filters out brief
# call-ups that would skew age/experience averages).
MIN_GAMES_PLAYED = 5

# For the Corsi line-role analysis, require a fuller workload.
MIN_GAMES_CORSI = 10

# A skater averaging fewer than this many minutes per game is treated as a
# "third/fourth line" (bottom-six) player.
LAST_LINE_TOI_THRESHOLD = 10.0

# Multi-team season rows on hockey-reference use these team codes; they are the
# combined totals for a traded player and are dropped where per-team rows matter.
MULTI_TEAM_CODES = ["2TM", "3TM", "4TM"]

# Experience is only computed back to this year (the data starts at 2000, so
# experience counts are left-censored before then).
EXPERIENCE_MIN_YEAR = 2020

# ---------------------------------------------------------------------------
# Team name -> abbreviation (standings files use full names)
# ---------------------------------------------------------------------------
TEAM_NAME_TO_ABBREV = {
    "Anaheim Ducks": "ANA",
    "Arizona Coyotes": "ARI",
    "Phoenix Coyotes": "PHX",
    "Boston Bruins": "BOS",
    "Buffalo Sabres": "BUF",
    "Carolina Hurricanes": "CAR",
    "Columbus Blue Jackets": "CBJ",
    "Calgary Flames": "CGY",
    "Chicago Blackhawks": "CHI",
    "Colorado Avalanche": "COL",
    "Dallas Stars": "DAL",
    "Detroit Red Wings": "DET",
    "Edmonton Oilers": "EDM",
    "Florida Panthers": "FLA",
    "Los Angeles Kings": "LAK",
    "Minnesota Wild": "MIN",
    "Montreal Canadiens": "MTL",
    "New Jersey Devils": "NJD",
    "Nashville Predators": "NSH",
    "New York Islanders": "NYI",
    "New York Rangers": "NYR",
    "Ottawa Senators": "OTT",
    "Philadelphia Flyers": "PHI",
    "Pittsburgh Penguins": "PIT",
    "San Jose Sharks": "SJS",
    "St. Louis Blues": "STL",
    "Tampa Bay Lightning": "TBL",
    "Toronto Maple Leafs": "TOR",
    "Vancouver Canucks": "VAN",
    "Vegas Golden Knights": "VEG",
    "Winnipeg Jets": "WPG",
    "Seattle Kraken": "SEA",
    "Utah Mammoth": "UTA",
    "Atlanta Thrashers": "ATL",
}


def reg_years():
    """Regular-stat season years, skipping the lockout."""
    return [y for y in range(REG_START, REG_END + 1) if y != LOCKOUT_YEAR]


def adv_years():
    """Advanced-stat season years."""
    return list(range(ADV_START, ADV_END + 1))


def records_years():
    """Team-standings season years."""
    return list(range(RECORDS_START, RECORDS_END + 1))
