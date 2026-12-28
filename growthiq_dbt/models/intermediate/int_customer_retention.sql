{{ config(materialized='view') }}

SELECT
    cohort_month,
    month_number,
    cohort_size,
    active_users,
    retention_rate_pct
FROM {{ ref('stg_cohort_retention_analysis') }}
