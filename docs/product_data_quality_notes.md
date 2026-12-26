# GrowthIQ AI — Product Data Quality Notes

**Analysis:** Product performance and item-level event completeness  
**Source:** `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`  
**Period:** 1 November 2020–31 January 2021

## Finding

The improved product performance query also shows zero recorded product views for the visible top-selling products. Changing the grouping from product ID, name and category to product ID alone did not resolve the issue. These zero values should not be interpreted as proof that customers never viewed those products.

## Validation evidence

| Event | Total events | Events with items | Events without items | Events with at least one populated product ID passing basic checks |
|---|---:|---:|---:|---:|
| view_item | 386,068 | 241,876 | 144,192 | 241,876 |
| add_to_cart | 58,543 | 58,543 | 0 | 58,543 |
| purchase | 5,692 | 5,690 | 2 | 5,242 |

Approximately 37.35% of product-view events have no item details. Missing item information is confirmed; the exact reason for the unmatched product views among the observed top sellers has not been established.

## Reporting decision

- Retain item-level revenue, units sold and purchasing user identifiers for the observed valid-ID purchase records, with the source coverage limitation documented.
- Report cart additions as recorded item occurrences, not unique customers or sequential funnel conversions.
- Exclude product-level view-to-cart and view-to-purchase conversion rates from the final dashboard until product-level event matching and coverage can be validated.
- Preserve the original query and results for reproducibility. Do not replace missing information with invented observations or treat zero recorded views as evidence of zero actual views.
- Use the separate user-level and ordered session-level analyses for customer journey reporting, with their own definitions and limitations.

## Portfolio takeaway

This investigation demonstrates data profiling, data completeness validation, SQL debugging, product-key analysis and responsible KPI design. A trustworthy business report must distinguish observed results from missing or unreliable information.

## Supporting project files

- `sql/product_data_quality_check.sql`
- `data/processed/product_data_quality_check.csv`
- `sql/product_performance_analysis.sql`
- `data/processed/product_performance_analysis.csv`

