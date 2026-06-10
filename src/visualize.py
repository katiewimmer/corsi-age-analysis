"""
Step 3 - Visualizations.

Renders the project's figures into ``figures/``:

    01_age_and_player_count.png   avg skater age + player count per season
    02_age_distribution.png       age distribution, history vs. current season
    03_experience_trend.png       average NHL experience per season
    04_age_bubble_by_role.png     player counts by age & line role (bubbles)
    05_age_boxplot_by_role.png    age distribution by line role, per season
    06_last_line_corsi_trend.png  average bottom-six Corsi per season
    07_winpct_vs_corsi.png        team win% vs. bottom-six Corsi (+ regression)

The palette is a cool "rink" set — ice blue and a warm contrast — applied
consistently so the figures read as a coherent group rather than matplotlib
defaults. Top-six is always blue, bottom-six always orange.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # headless rendering
import matplotlib.pyplot as plt
import numpy as np

from . import age_analysis, config, corsi_analysis

# --- Palette ----------------------------------------------------------------
TOP_LINE = "#1F6FB2"     # top-six / primary blue
LAST_LINE = "#E08A1E"    # bottom-six / warm orange
ACCENT = "#C8102E"       # regression / emphasis red
INK = "#1A1A2E"
SLATE = "#6B7A8F"

plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": SLATE,
        "axes.labelcolor": INK,
        "axes.titlecolor": INK,
        "axes.titleweight": "bold",
        "text.color": INK,
        "xtick.color": SLATE,
        "ytick.color": SLATE,
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 110,
    }
)


def _save(fig, name: str):
    path = config.FIGURES_DIR / name
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  wrote {path}")


# ---------------------------------------------------------------------------
# Question 1 - age & experience
# ---------------------------------------------------------------------------
def plot_age_and_player_count(df_all_reg):
    """Average skater age (left axis) and player count (right axis) per season."""
    aby = age_analysis.age_by_year(df_all_reg)

    fig, ax1 = plt.subplots(figsize=(10, 5))
    line_avg, = ax1.plot(aby["Year"], aby["avg_age"], "-", color=TOP_LINE,
                         linewidth=2.5, label="Average age")
    ax1.set_xlabel("Season (year)")
    ax1.set_ylabel("Age (years)")
    ax1.set_title(f"NHL skater age & player count by season (GP >= {config.MIN_GAMES_PLAYED})")

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    line_n, = ax2.plot(aby["Year"], aby["n_players"], "--", color=LAST_LINE,
                       linewidth=2, label="Number of players")
    ax2.set_ylabel("Number of players")

    lines = [line_avg, line_n]
    ax1.legend(lines, [l.get_label() for l in lines], loc="best", frameon=False)
    fig.tight_layout()
    _save(fig, "01_age_and_player_count.png")


def plot_age_distribution(df_all_reg, current_year=config.REG_END):
    """Overlaid, normalized age histograms: history vs. the current season."""
    historical, current = age_analysis.age_distributions(df_all_reg, current_year)
    lo = int(min(historical.min(), current.min()))
    hi = int(max(historical.max(), current.max())) + 1
    bins = np.arange(lo, hi + 1, 1)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(historical, bins=bins, density=True, alpha=0.6, color=TOP_LINE,
            label=f"{config.REG_START}-{current_year - 1}")
    ax.hist(current, bins=bins, density=True, alpha=0.6, color=LAST_LINE,
            label=f"{current_year}")
    ax.set_xlabel("Age")
    ax.set_ylabel("Density")
    ax.set_title(f"Age distribution: {config.REG_START}-{current_year - 1} vs. {current_year}")
    ax.legend(frameon=False)
    fig.tight_layout()
    _save(fig, "02_age_distribution.png")


def plot_experience_trend(df_all_reg):
    """Average years of NHL experience per season over the experience window."""
    exp = age_analysis.experience_by_year(df_all_reg)

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(exp["Year"], exp["avg_experience"], marker="o", color=TOP_LINE, linewidth=2)
    ax.set_xlabel("Season")
    ax.set_ylabel("Average years of experience")
    ax.set_title(
        f"Average NHL experience by season "
        f"({config.EXPERIENCE_MIN_YEAR}-{config.REG_END}, GP >= {config.MIN_GAMES_PLAYED})"
    )
    fig.tight_layout()
    _save(fig, "03_experience_trend.png")


# ---------------------------------------------------------------------------
# Question 2 - line role & Corsi
# ---------------------------------------------------------------------------
def plot_age_bubble_by_role(df_corsi):
    """Bubble plot: player counts by age and line role across seasons."""
    agg = corsi_analysis.player_counts_by_age_role(df_corsi)
    agg_top = agg[agg["last_line"] == 0]
    agg_last = agg[agg["last_line"] == 1]
    scale = 20

    fig, ax = plt.subplots(figsize=(15, 6))
    ax.scatter(agg_top["Year"], agg_top["Age"], s=agg_top["n_players"] * scale,
               alpha=0.6, color=TOP_LINE, label="Top line")
    ax.scatter(agg_last["Year"], agg_last["Age"], s=agg_last["n_players"] * scale,
               alpha=0.6, color=LAST_LINE, label="3rd/4th line")

    years = np.sort(df_corsi["Year"].astype(int).unique())
    ax.set_xticks(years)
    ax.set_xticklabels(years, rotation=45)
    ax.set_xlabel("Year")
    ax.set_ylabel("Age")
    ax.set_title("Player age by season (bubble size = number of players)")
    ax.legend(title="Line role", frameon=False)
    fig.tight_layout()
    _save(fig, "04_age_bubble_by_role.png")


def plot_age_boxplot_by_role(df_corsi):
    """Side-by-side age box plots for top-six vs. bottom-six, per season."""
    years = np.sort(df_corsi["Year"].astype(int).unique())
    top = [df_corsi.loc[(df_corsi["Year"] == y) & (df_corsi["last_line"] == 0), "Age"] for y in years]
    last = [df_corsi.loc[(df_corsi["Year"] == y) & (df_corsi["last_line"] == 1), "Age"] for y in years]

    fig, ax = plt.subplots(figsize=(13, 6))
    x = np.arange(len(years))
    width = 0.35
    bp_top = ax.boxplot(top, positions=x - width / 2, widths=width, patch_artist=True)
    bp_last = ax.boxplot(last, positions=x + width / 2, widths=width, patch_artist=True)

    for box in bp_top["boxes"]:
        box.set_facecolor(TOP_LINE)
        box.set_alpha(0.8)
    for box in bp_last["boxes"]:
        box.set_facecolor(LAST_LINE)
        box.set_alpha(0.8)
    for bp in (bp_top, bp_last):
        for median in bp["medians"]:
            median.set_color(INK)

    ax.set_xticks(x)
    ax.set_xticklabels(years, rotation=45)
    ax.set_xlabel("Year")
    ax.set_ylabel("Age")
    ax.set_title("Age distribution by line role, by season")
    ax.legend([bp_top["boxes"][0], bp_last["boxes"][0]],
              ["Top line", "3rd/4th line"], loc="best", frameon=False)
    fig.tight_layout()
    _save(fig, "05_age_boxplot_by_role.png")


def plot_last_line_corsi_trend(df_corsi_subset):
    """Average bottom-six Corsi (CF%) per season."""
    yearly = corsi_analysis.last_line_corsi_by_year(df_corsi_subset)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(yearly["Year"], yearly["average_corsi"], marker="o", color=LAST_LINE, linewidth=2)
    ax.set_xlabel("Year")
    ax.set_ylabel("Average Corsi (CF%)")
    ax.set_title("Average Corsi of bottom-six (3rd/4th line) players")
    ax.grid(True, alpha=0.25)
    years = np.sort(yearly["Year"].unique())
    ax.set_xticks(years)
    ax.set_xticklabels(years, rotation=45)
    fig.tight_layout()
    _save(fig, "06_last_line_corsi_trend.png")


def plot_winpct_vs_corsi(df_corsi_subset):
    """Scatter of team win% vs. bottom-six Corsi, with a linear fit."""
    clean, corr, slope, intercept = corsi_analysis.win_pct_vs_corsi(df_corsi_subset)
    x = clean["average_last_line_corsi"].to_numpy()
    y = clean["win_pct"].to_numpy()
    order = np.argsort(x)

    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    ax.scatter(x, y, alpha=0.5, color=TOP_LINE, label="Teams")
    ax.plot(x[order], slope * x[order] + intercept, color=ACCENT, linewidth=3,
            label=f"Linear fit (r = {corr:.2f})")
    ax.set_xlabel("Average bottom-six Corsi (CF%)")
    ax.set_ylabel("Winning percentage (W / (W+L))")
    ax.set_title("Team win percentage vs. bottom-six Corsi")
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    _save(fig, "07_winpct_vs_corsi.png")
    return corr
