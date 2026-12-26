# GrowthIQ AI — SQL Restoration Notes

This bundle fills the gaps in the local project inventory checked on 26 December 2026.

## Installation

Extract the ZIP and copy the contents of its sql/, docs/ and data/processed/ folders into the corresponding existing folders in the GrowthIQ project. Do not replace the existing folders or overwrite existing files without reviewing them.

The two already saved SQL scripts (traffic_acquisition_analysis.sql and cohort_retention_analysis.sql) are intentionally not included.

## Query provenance

- Restored from the queries shared during training: daily_revenue_analysis, conversion_funnel, session_funnel_analysis, product_data_quality_check, product_performance_analysis (final revised version).
- Reconstructed from the earlier analyses: dataset_profile, event_frequency, device_performance, geographic_performance. Their exact original queries were not available in full; compare their output columns with existing CSV files and notebooks before automation.
- The data-quality CSV was transcribed from the verified screenshot of the BigQuery validation results. It is an aggregate result, not raw event data.
- The SQL files are formatted for BigQuery GoogleSQL. They have not been rerun against BigQuery as part of preparing this bundle. Only rerun as needed and check estimated bytes processed and your project quota first.
- Keep your existing .gitignore protecting data files and credentials. Do not publish any credentials or personal data embedded in notebook cells or outputs.

## Scope limitations

The data is historical and obfuscated. User identifiers do not necessarily equal people. Recorded purchase events may not equal distinct transactions. The ordered session funnel excludes ties in timestamps and does not guarantee an identical product at every stage. Product views should not be used for product-level conversion reporting until data quality issues are resolved.
