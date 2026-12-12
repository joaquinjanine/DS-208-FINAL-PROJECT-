"""Data cleaning, geographic disambiguation, and audit logging for Cebu listings."""

from typing import Tuple
import pandas as pd

CEBU_LGU_KEYWORDS = {
    "cebu", "mandaue", "lapu", "talisay", "minglanilla", "consolacion",
    "liloan", "compostela", "danao", "carcar", "naga", "cordova",
    "san fernando", "sanfernando", "bogo", "toledo", "balamban",
    "bantayan", "daanbantayan", "medellin", "borbon", "catmon",
    "sogod", "carmen", "asturias", "tuburan", "tabuelan", "tabogon",
    "san remigio", "santa fe", "madridejos", "pilar", "poro", "tudela",
    "san francisco", "sibonga", "argao", "dalaguete", "alcoy", "boljoon",
    "oslob", "santander", "samboan", "ginatilan", "malabuyoc", "alegria",
    "badian", "moalboal", "alcantara", "ronda", "dumanjug", "barili",
    "aloguinsan", "pinamungajan",
}

RESIDENTIAL_TYPES = {"condo", "house", "townhouse", "apartment"}


def is_cebu_listing(row: pd.Series) -> bool:
    """Determine whether a listing belongs to Cebu Province.

    Disambiguates identically named LGUs across the Philippines (e.g., Talisay
    in Batangas/Negros Occidental, Danao in Bohol, Naga in Camarines Sur, Pilar
    in Bataan) by verifying ``province`` first and falling back to explicit Cebu
    string tokens or Cebu island/Mactan/Camotes/Bantayan coordinates when
    ``province`` is missing.

    Args:
        row: A single DataFrame row containing ``province``, ``city``, ``lat``, and ``lng``.

    Returns:
        ``True`` if the listing is verified to be in Cebu Province, else ``False``.
    """
    prov = str(row["province"]).strip().lower() if pd.notna(row.get("province")) else ""
    city = str(row["city"]).strip().lower() if pd.notna(row.get("city")) else ""
    lat = row.get("lat")
    lng = row.get("lng")

    if prov and prov != "cebu":
        return False
    if prov == "cebu":
        return True
    if "cebu" in city or "centralvisayas" in city or "lapu" in city:
        return True
    if pd.notna(lat) and pd.notna(lng):
        if not (9.4 <= lat <= 11.6 and 123.3 <= lng <= 124.6):
            return False
        if lat < 10.22 and lng > 123.75:  # Exclude Bohol island
            return False
        if any(keyword in city for keyword in CEBU_LGU_KEYWORDS):
            return True
    return False


def standardize_cebu_lgu(city_val: str) -> str:
    """Normalize noisy portal city strings into canonical Cebu LGU names.

    Maps neighborhood-prefixed strings (such as ``'Cebu It Park Cebu City'``
    and ``'Cebu Business Park Cebu City'``) to ``'Cebu City'`` and unifies
    spelling variants (e.g., ``'Lapu'``, ``'City of Carcar'``, ``'Sanfernando'``).

    Args:
        city_val: Raw ``city`` string from the listing record.

    Returns:
        Standardized Cebu LGU name in title case.
    """
    s = str(city_val).strip().lower()
    if "cebu it park" in s or "cebu business park" in s or "cebu city" in s:
        return "Cebu City"
    if "lapu" in s:
        return "Lapu-Lapu City"
    if "mandaue" in s:
        return "Mandaue City"
    if "talisay" in s:
        return "Talisay City"
    if "carcar" in s:
        return "Carcar City"
    if "danao" in s:
        return "Danao City"
    if "bogo" in s:
        return "Bogo City"
    if "toledo" in s:
        return "Toledo City"
    if "sanfernando" in s or "san fernando" in s:
        return "San Fernando"
    return str(city_val).replace("City of ", "").strip().title()


def clean_cebu_residential_listings(
    df_raw: pd.DataFrame,
    low_quantile: float = 0.01,
    high_quantile: float = 0.99,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Filter, deduplicate, standardize, and trim outliers for Cebu residential sales.

    Args:
        df_raw: Raw nationwide listings DataFrame from :func:`load_raw_listings`.
        low_quantile: Lower quantile cutoff for ``price_per_sqm_calc`` outlier removal.
        high_quantile: Upper quantile cutoff for ``price_per_sqm_calc`` outlier removal.

    Returns:
        A tuple ``(df_clean, audit_df)`` where ``df_clean`` is the analysis-ready
        Cebu residential DataFrame and ``audit_df`` records row counts before and
        after each step alongside the rationale.
    """
    audit_records = []

    def record_step(step_name: str, frame: pd.DataFrame, reason: str) -> None:
        prev_count = audit_records[-1]["rows_remaining"] if audit_records else len(frame)
        audit_records.append(
            {
                "step": step_name,
                "rows_remaining": len(frame),
                "rows_removed": prev_count - len(frame),
                "why": reason,
            }
        )

    df = df_raw.copy()
    record_step("0. Raw Extracted Data", df, "Initial nationwide dataset parsed from listings.csv")

    df = df[df.apply(is_cebu_listing, axis=1)].copy()
    record_step(
        "1. Geographic Scope (Cebu)",
        df,
        "Retain only verified Cebu listings and exclude same-name LGUs in other provinces (e.g., Talisay Batangas, Danao Bohol)",
    )

    df = df[df["listing_type"].astype(str).str.lower() == "sale"].copy()
    df = df[df["property_type"].astype(str).str.lower().isin(RESIDENTIAL_TYPES)].copy()
    record_step(
        "2. Residential Sales Only",
        df,
        "Keep residential homes (condo, house, townhouse, apartment) for sale; exclude vacant lots and commercial properties",
    )

    df = df.drop_duplicates(subset=["canonical_id"], keep="last").copy()
    record_step(
        "3. Deduplication",
        df,
        "Remove cross-portal duplicate listings using canonical_id",
    )

    df = df.dropna(subset=["price_php", "sqm", "city"]).copy()
    df = df[(df["price_php"] > 0) & (df["sqm"] > 0)].copy()
    record_step(
        "4. Valid Price & Floor Area",
        df,
        "Drop records missing price_php, sqm, or city, or containing non-positive values",
    )

    df["lgu"] = df["city"].apply(standardize_cebu_lgu)
    df["price_per_sqm_calc"] = df["price_php"] / df["sqm"]

    q_low, q_high = df["price_per_sqm_calc"].quantile([low_quantile, high_quantile])
    df = df[(df["price_per_sqm_calc"] >= q_low) & (df["price_per_sqm_calc"] <= q_high)].copy()
    record_step(
        "5. Outlier Removal (1%–99%)",
        df,
        "Remove extreme scraper/typo anomalies (e.g., ₱168.8M/m² or ₱2.5k/m²)",
    )

    audit_df = pd.DataFrame(audit_records)
    return df, audit_df
