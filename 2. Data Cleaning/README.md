# 2. Data Cleaning

## Data Quality Issues Found

### Issue 1 — Deal Stage Normalization
- **Problem:** "Closedwon" variant found alongside "Closed Won"
- **Fix:** Mapped all variants to standard stage names
- **Impact:** Win rate calculations would undercount wins

### Issue 2 — Region Name Variants (8 variants → 5 regions)
- **Problem:** "Ho Chi Minh", "Mien Nam", "Mien Bac" — mix of English and transliterated Vietnamese
- **Fix:** Mapped all to standard English region names (South Region, North Region, etc.)
- **Impact:** Regional analysis would split the same region into multiple groups

### Issue 3 — Invalid Industry Values (13 records)
- **Problem:** 13 records have numeric values in the Industry column (e.g., "45.2", "33.1")
- **Likely cause:** Gross_Margin_% data accidentally placed in wrong column during data entry
- **Fix:** Flagged as INVALID; excluded from industry-level analysis
- **Impact:** Segment reports by industry would include meaningless numeric "industries"

### Issue 4 — Negative Discount Values
- **Problem:** Some Discount_Pct values are negative
- **Fix:** Applied `clip(lower=0)` — negative discounts treated as 0%
- **Impact:** Avg discount calculations would be understated

## Cleaning Summary

| Issue | Records Affected | Action |
|-------|-----------------|--------|
| Stage name variants | ~15 | Normalized to standard stages |
| Region name variants | ~8 | Mapped to 5 standard regions |
| Invalid industry values | 13 | Flagged INVALID, excluded |
| Negative discounts | ~5 | Clipped to 0 |
