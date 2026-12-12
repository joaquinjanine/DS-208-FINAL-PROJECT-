"""Exploratory pricing analysis and visualization helpers for Cebu residential listings."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def summarize_by_lgu(df_clean: pd.DataFrame, min_count: int = 1) -> pd.DataFrame:
    """Summarize median and mean sale prices and PHP/m² by standardized Cebu LGU.

    Args:
        df_clean: Cleaned Cebu residential DataFrame containing ``lgu``,
            ``price_per_sqm_calc``, and ``price_php``.
        min_count: Minimum listing count required for an LGU to be included.

    Returns:
        DataFrame sorted descending by ``median_price_per_sqm``.
    """
    summary = (
        df_clean.groupby("lgu", as_index=False)
        .agg(
            listing_count=("price_per_sqm_calc", "count"),
            median_price_per_sqm=("price_per_sqm_calc", "median"),
            mean_price_per_sqm=("price_per_sqm_calc", "mean"),
            median_price_php=("price_php", "median"),
        )
    )
    summary = summary[summary["listing_count"] >= min_count].copy()
    return summary.sort_values("median_price_per_sqm", ascending=False).reset_index(drop=True)


def summarize_by_lgu_and_type(df_clean: pd.DataFrame, min_count: int = 1) -> pd.DataFrame:
    """Summarize median PHP/m² by Cebu LGU and property type.

    Args:
        df_clean: Cleaned Cebu residential DataFrame containing ``lgu``,
            ``property_type``, and ``price_per_sqm_calc``.
        min_count: Minimum listing count required for a group to be included.

    Returns:
        DataFrame sorted descending by ``median_price_per_sqm``.
    """
    grouped = (
        df_clean.groupby(["lgu", "property_type"], as_index=False)
        .agg(
            listing_count=("price_per_sqm_calc", "count"),
            median_price_per_sqm=("price_per_sqm_calc", "median"),
            median_price_php=("price_php", "median"),
        )
    )
    grouped = grouped[grouped["listing_count"] >= min_count].copy()
    return grouped.sort_values("median_price_per_sqm", ascending=False).reset_index(drop=True)


def summarize_cebu_city_micro_hubs(df_clean: pd.DataFrame) -> pd.DataFrame:
    """Compare Cebu City business/IT hub tags against broader Cebu City listings.

    Args:
        df_clean: Cleaned Cebu residential DataFrame containing ``lgu``,
            ``city``, and ``price_per_sqm_calc``.

    Returns:
        DataFrame comparing ``Cebu IT Park``, ``Cebu Business Park``, and
        ``Other Cebu City`` listings.
    """
    cebu_city = df_clean[df_clean["lgu"] == "Cebu City"].copy()
    raw_city_lower = cebu_city["city"].astype(str).str.lower()

    def classify_hub(city_str: str) -> str:
        s = str(city_str).lower()
        if "cebu it park" in s:
            return "Cebu IT Park"
        if "cebu business park" in s:
            return "Cebu Business Park"
        return "Other Cebu City"

    cebu_city["micro_hub"] = raw_city_lower.apply(classify_hub)
    return (
        cebu_city.groupby("micro_hub", as_index=False)
        .agg(
            listing_count=("price_per_sqm_calc", "count"),
            median_price_per_sqm=("price_per_sqm_calc", "median"),
            mean_price_per_sqm=("price_per_sqm_calc", "mean"),
            median_price_php=("price_php", "median"),
        )
        .sort_values("median_price_per_sqm", ascending=False)
        .reset_index(drop=True)
    )


def plot_lgu_price_per_sqm(
    lgu_summary: pd.DataFrame,
    output_path: str | Path | None = None,
) -> plt.Figure:
    """Create a horizontal bar chart of median PHP/m² across Cebu LGUs.

    Args:
        lgu_summary: Output DataFrame from :func:`summarize_by_lgu`.
        output_path: Optional file path to save the rendered PNG figure.

    Returns:
        The ``matplotlib.figure.Figure`` instance.
    """
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(
        data=lgu_summary,
        x="median_price_per_sqm",
        y="lgu",
        hue="lgu",
        legend=False,
        palette="viridis",
        ax=ax,
    )
    ax.set_title("Median Residential Price per m² Across Cebu LGUs (PHP/m²)")
    ax.set_xlabel("Median Price per m² (PHP)")
    ax.set_ylabel("Cebu LGU")

    for idx, row in lgu_summary.iterrows():
        ax.text(
            row["median_price_per_sqm"] + 1500,
            idx,
            f"₱{row['median_price_per_sqm']:,.0f} (n={int(row['listing_count'])})",
            va="center",
            fontsize=9,
        )

    fig.tight_layout()
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=150)
    return fig
