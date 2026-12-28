{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'cohort_retention_analysis') }}
