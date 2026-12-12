"""# Cebu Residential Property Price Analysis

This project analyzes how geographic location and micro-hubs drive residential property prices across Cebu, utilizing cleaned, deduplicated web-scraped listings.

## Key Findings

### 1. Geographic Dominance
- **Cebu City** and **Mandaue City** command the highest regional premiums with median prices per square meter of **₱149,458** and **₱139,143**, respectively.
- **Lapu-Lapu City** remains highly active with a median of **₱125,074/m²** over **1,512 listings**.

### 2. Premium Micro-Hubs
Within Cebu City, premium master-planned districts command substantial markups:
- **Cebu IT Park**: ₱212,396/m² (Median)
- **Cebu Business Park**: ₱208,333/m² (Median)
- **Other Cebu City**: ₱146,154/m² (Median)

### 3. Property Type Breakdown
- Condominiums represent the highest density and price rate per square meter across major economic centers.
- Townhouses and traditional houses offer significantly lower price-to-space ratios, especially in emerging suburban municipal areas such as Liloan, Minglanilla, and Consolacion.

---

## Project Structure
- `src/io_loader.py`: Handles raw CSV ingestion.
- `src/cleaning.py`: Performs geo-filtering, residential property categorization, deduplication, and extreme outlier clipping.
- `src/analysis.py`: Summarizes geographic and category trends, and produces the final visualizations.
- `test/`: Contains unit and integration pipeline tests.

---

## Conclusions & Recommendations
- **For Developers**: Prioritize development along transition borders (e.g., Liloan, Cordova, Consolacion) where upcoming infrastructure expands city accessibility.
- **For Homebuyers**: Target established municipalities like Talisay City or Minglanilla for high space value without losing proximity to the economic core.

## Dataset Limitations
- **Quality**: The dataset is derived from portal scraping and is susceptible to duplicates, human entry error, and price lagging.
- **Scope**: Lacks qualitative parameters such as building age, specific amenities, structural metrics, or developer tier.
