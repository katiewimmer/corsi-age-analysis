# Data

## Raw inputs (`data/raw/`)

Per-season CSVs exported from [hockey-reference.com](https://www.hockey-reference.com/).
There are three tables per season:

| Pattern | Years | Description |
|---|---|---|
| `<year>_season_reg.csv` | 2000-2026 (no 2005) | Basic skater stats (goals, assists, games, age, TOI, …). |
| `<year>_season_adv.csv` | 2008-2026 | Advanced stats including Corsi (`CF`, `CA`, `CF%`, `CF% rel`). |
| `<year>_records.csv` | 2008-2026 | Team standings (wins, losses, average age). |

Seasons are labeled by their later year (the 2024-25 season is `2025`). **2005 is
absent** — the NHL lockout meant no season was played. **Corsi data starts in 2008**,
since the metric was introduced for the 2007-08 season.

Each raw file keeps its real column header on the **second row**, which is why the
loaders read with `header=1` (regular/advanced) or skip to `iloc[1]` (records).

> The 2025-26 season figures reflect a partial season (data pulled mid-November
> 2025), which is why player counts dip for `2026`.

## Derived datasets (rebuilt, not committed)

Running `python -m src.build_dataset` (or the pipeline) regenerates these from the
raw files; they're git-ignored:

| File | Description |
|---|---|
| `df_all.csv` | Regular + advanced stats merged per player-season, goalies and league-average rows removed (2008+). |
| `df_all_corsi_subset.csv` | Per-skater Corsi table with each player tagged top-six vs. bottom-six by average ice time. |

The merge uses hockey-reference's `-9999` per-player identifier column, so it stays
correct even for players who share a name.

## Regenerate

```bash
python -m src.build_dataset    # writes the two derived CSVs
# or
python -m src.pipeline         # builds data + all figures
```
