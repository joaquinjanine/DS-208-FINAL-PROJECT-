"""Unit tests for Cebu residential property loading, cleaning, and analysis functions."""

import pandas as pd
from src.analysis import summarize_by_lgu
from src.cleaning import clean_cebu_residential_listings, is_cebu_listing, standardize_cebu_lgu


def test_standardize_cebu_lgu_maps_hubs_and_variants() -> None:
    assert standardize_cebu_lgu("Cebu It Park Cebu City") == "Cebu City"
    assert standardize_cebu_lgu("Cebu Business Park Cebu City") == "Cebu City"
    assert standardize_cebu_lgu("Lapu") == "Lapu-Lapu City"
    assert standardize_cebu_lgu("City of Carcar") == "Carcar City"


def test_is_cebu_listing_excludes_non_cebu_same_name_lgus() -> None:
    batangas_talisay = pd.Series(
        {"province": "Batangas", "city": "Talisay", "lat": 14.10, "lng": 121.02}
    )
    cebu_city_row = pd.Series(
        {"province": "Cebu", "city": "Cebu City", "lat": 10.31, "lng": 123.89}
    )
    assert is_cebu_listing(batangas_talisay) is False
    assert is_cebu_listing(cebu_city_row) is True


def test_clean_and_summarize_pipeline() -> None:
    sample_raw = pd.DataFrame(
        [
            {
                "listing_id": "L1",
                "canonical_id": "C1",
                "listing_type": "sale",
                "property_type": "condo",
                "price_php": 5_000_000.0,
                "sqm": 50.0,
                "city": "Cebu It Park Cebu City",
                "province": "Cebu",
                "lat": 10.33,
                "lng": 123.90,
            },
            {
                "listing_id": "L2",
                "canonical_id": "C2",
                "listing_type": "sale",
                "property_type": "house",
                "price_php": 6_000_000.0,
                "sqm": 100.0,
                "city": "Liloan",
                "province": "Cebu",
                "lat": 10.40,
                "lng": 123.99,
            },
        ]
    )

    df_clean, audit_df = clean_cebu_residential_listings(
        sample_raw, low_quantile=0.0, high_quantile=1.0
    )
    assert len(df_clean) == 2
    assert not audit_df.empty

    summary = summarize_by_lgu(df_clean)
    assert list(summary["lgu"]) == ["Cebu City", "Liloan"]
    assert summary.loc[0, "median_price_per_sqm"] == 100_000.0
