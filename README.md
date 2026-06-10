# Fact-Checking the NHL "Development League" Take

An exploratory data analysis that puts two on-air hockey claims to the test. On a *Spittin' Chiclets* episode, former NHLers Sean Avery and Paul Bissonette argued the league had "gotten so young so fast" that it had "turned into a bit of a development league," and that the path to sticking around is to "get your Corsi rating up" on a grinding bottom-six line. Both claims came with specific numbers — so this project checks them against 25 seasons of real data.

> Katherine Wimmer — Data 720 final project. Framing in [`docs/Proposal.pdf`](docs/Proposal.pdf).

---

## The two questions

**1. Has the NHL actually gotten younger / less experienced?**
No. Average skater age in the 2025-26 season sits at the *top* of the 2008-2026 range, and average years of experience have trended **up**, not down. Age and experience are strongly correlated (r ≈ 0.88), as expected.

**2. Does bottom-six ("third/fourth line") Corsi relate to winning?**
Somewhat. Teams whose bottom-six players post higher Corsi do tend to win more, but the relationship is **modest** (r ≈ 0.29) — real, but far from the whole story.

## Data

All data is real, exported from [hockey-reference.com](https://www.hockey-reference.com/): per-season basic stats (2000-2026), advanced/Corsi stats (2008-2026), and team standings (2008-2026). Seasons are labeled by their later year; 2005 is absent (lockout) and Corsi begins in 2008. See [`data/README.md`](data/README.md) for the file layout and the rebuild step. The whole project regenerates from the raw files — no manual data prep required.

## Repository layout

```
nhl_age_corsi/
├── src/
│   ├── config.py           # paths, season ranges, thresholds, team-name map
│   ├── build_dataset.py    # load raw files, merge reg+adv, clean, classify line role
│   ├── age_analysis.py     # Q1: age & experience aggregations
│   ├── corsi_analysis.py   # Q2: line-role, Corsi, team records, win% regression
│   ├── visualize.py        # render all seven figures
│   └── pipeline.py         # build datasets + all figures end to end
├── notebooks/
│   ├── 01_age_and_experience.ipynb   # Q1 walkthrough
│   └── 02_corsi_and_winning.ipynb    # Q2 walkthrough
├── data/      # raw season files (committed) + derived CSVs (rebuilt) — see data/README.md
├── figures/   # the seven generated figures — see figures/README.md
├── docs/      # the project proposal (PDF)
├── requirements.txt
├── LICENSE
└── README.md
```

## Quick start

```bash
git clone <your-repo-url>
cd nhl_age_corsi
python -m venv .venv && source .venv/bin/activate   # optional
pip install -r requirements.txt

# Rebuild the datasets and regenerate every figure from the raw data
python -m src.pipeline
```

Then open the notebooks:

- `notebooks/01_age_and_experience.ipynb` — the age/experience question.
- `notebooks/02_corsi_and_winning.ipynb` — the Corsi/winning question.

Both are committed with their outputs already executed, so they render on GitHub without running anything.

## How the pipeline works

1. **Build datasets** (`build_dataset.py`). Loads each season's basic and advanced CSVs, concatenates them with a `Year` column, and merges them on hockey-reference's per-player `-9999` identifier (robust to duplicate names). Goalies and "League Average" footer rows are removed. Average ice time per game classifies each skater as top-six or bottom-six.
2. **Question 1** (`age_analysis.py`). Collapses mid-season-trade duplicates, enforces a 5-game minimum, and computes average/median age, player counts, and an experience trend, plus the age-experience correlation.
3. **Question 2** (`corsi_analysis.py`). Aggregates bottom-six Corsi by season and by team, joins team win/loss records, and fits win% against bottom-six Corsi.
4. **Visualize** (`visualize.py`). Renders the seven figures in `figures/`.

## A note on reproducibility

Because the raw season files are included, every number and figure in this repo regenerates from scratch — the two derived CSVs (`df_all.csv`, `df_all_corsi_subset.csv`) are rebuilt by the pipeline rather than committed. The original analysis pulled 2025-26 data mid-season, so current-season player counts are partial; the conclusions are unaffected.

## License

MIT — see [`LICENSE`](LICENSE).
