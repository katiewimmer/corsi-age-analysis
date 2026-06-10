# Figures

All figures are regenerated from the real raw data by `src/visualize.py`.
Regenerate them with `python -m src.pipeline`.

Throughout, **top-six players are blue and bottom-six ("3rd/4th line") are orange**.

## Question 1 — age & experience

| File | What it shows |
|---|---|
| `01_age_and_player_count.png` | Average skater age and qualifying-player count per season. |
| `02_age_distribution.png` | Age distribution, full history vs. the current season. |
| `03_experience_trend.png` | Average years of NHL experience per season (2020-2026). |

## Question 2 — line role & Corsi

| File | What it shows |
|---|---|
| `04_age_bubble_by_role.png` | Player counts by age and line role (bubble size = count). |
| `05_age_boxplot_by_role.png` | Age distribution by line role, per season. |
| `06_last_line_corsi_trend.png` | Average bottom-six Corsi (CF%) per season. |
| `07_winpct_vs_corsi.png` | Team win% vs. bottom-six Corsi, with a linear fit (r ≈ 0.29). |
