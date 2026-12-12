# How Does Location Drive Residential Property Prices in Cebu?

## Research Question
**How does location (city/municipality and neighborhood hub) drive residential property sale prices and price-per-square-meter ($\text{PHP/m}^2$) across Cebu?**

Specifically, this project answers:
1. How do median residential sale prices and $\text{PHP/m}^2$ differ across Cebu LGUs (Cebu City, Lapu-Lapu City, Mandaue City, Liloan, Minglanilla, Talisay City, Consolacion)?
2. How much of the location premium is driven by property-type mix (high-density vertical condominiums in urban/resort cores vs. horizontal houses in suburban corridors)?
3. What do sub-city tags (such as Cebu IT Park and Cebu Business Park) reveal about micro-location premiums?

---

## Where the Data Comes From
* **Source File:** `listings.csv` (placed untouched inside `data/raw/listings.csv`)
* **Coverage:** 5,515 Philippine real estate listings collected across multiple property portals (`source_id` S01–S06), spanning active and historical listings from 2026 (`first_seen` / `last_seen`).
* **Key Fields:** `listing_id`, `canonical_id`, `listing_type`, `property_type`, `price_php`, `sqm`, `lot_area_m2`, `price_per_sqm`, `city`, `district`, `barangay`, `province`, `region`, `lat`, `lng`.

---

## Key Verified Findings (from `listings.csv`)
After auditing and cleaning 5,515 nationwide records down to **220 verified Cebu residential sale listings**:
* **Urban & Resort Core Premium:** **Cebu City** ($\text{₱142,800/m}^2$, $n=145$) and **Lapu-Lapu City** ($\text{₱142,460/m}^2$, $n=36$) lead major Cebu LGUs—commanding roughly **1.5×** the median price/$\text{m}^2$ of **Mandaue City** ($\text{₱94,367/m}^2$, $n=12$), **Liloan** ($\text{₱94,595/m}^2$, $n=7$), and **Minglanilla** ($\text{₱93,899/m}^2$, $n=6$), and **2.4×** that of **Talisay City** ($\text{₱59,662/m}^2$, $n=4$).
* **Property Mix Effect:** In Cebu City ($n=110$ condos vs. $n=35$ houses) and Lapu-Lapu City ($n=27$ condos vs. $n=9$ houses), condominiums trade at **$\text{₱163,829/m}^2$** and **$\text{₱154,762/m}^2$** respectively, more than double the $\text{PHP/m}^2$ of single-family houses in the same cities ($\text{₱77,042/m}^2$ and $\text{₱62,636/m}^2$).

---

## How to Run

1. **Place the raw dataset** (do not modify or commit it):
   ```bash
   cp /path/to/listings.csv data/raw/listings.csv
