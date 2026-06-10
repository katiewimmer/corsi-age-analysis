"""
Pipeline orchestrator.

Runs the whole project end to end from the raw hockey-reference files:

    raw season/records CSVs
        -> build datasets (df_all, df_all_reg, corsi subset)   [build_dataset]
        -> Question 1 figures (age & experience)                [visualize]
        -> Question 2 figures (line role & Corsi)               [visualize]

Usage
-----
    python -m src.pipeline

Everything is regenerated from the real raw data; no intermediate files are
required (the cached df_all.csv / corsi subset are rebuilt as a side effect).
"""

from __future__ import annotations

from . import build_dataset, corsi_analysis, visualize, age_analysis


def main() -> None:
    print("=" * 60)
    print("Building datasets from raw files...")
    print("=" * 60)
    df_all_reg, df_all, df_corsi_subset = build_dataset.build_all(save=True)

    # The bubble/box plots use the fuller line-role frame (GP >= 10), so rebuild
    # it here from df_all rather than the slimmer saved subset.
    df_corsi = build_dataset.add_line_role(df_all)

    print("\n" + "=" * 60)
    print("Question 1 — Is the league getting younger / less experienced?")
    print("=" * 60)
    visualize.plot_age_and_player_count(df_all_reg)
    visualize.plot_age_distribution(df_all_reg)
    visualize.plot_experience_trend(df_all_reg)

    aby = age_analysis.age_by_year(df_all_reg)
    latest = aby.iloc[-1]
    corr = age_analysis.age_experience_correlation(df_all_reg)
    print(f"\n  {int(latest['Year'])} average age: {latest['avg_age']:.2f} "
          f"(highest in range = {latest['avg_age'] >= aby['avg_age'].max() - 1e-9})")
    print(f"  Age vs. experience correlation: {corr:.3f}")

    print("\n" + "=" * 60)
    print("Question 2 — Does bottom-six Corsi relate to winning?")
    print("=" * 60)
    visualize.plot_age_bubble_by_role(df_corsi)
    visualize.plot_age_boxplot_by_role(df_corsi)
    visualize.plot_last_line_corsi_trend(df_corsi_subset)
    corr = visualize.plot_winpct_vs_corsi(df_corsi_subset)
    print(f"\n  Win% vs. bottom-six Corsi correlation: {corr:.3f}")

    print("\nDone. Figures written to figures/.")


if __name__ == "__main__":
    main()
