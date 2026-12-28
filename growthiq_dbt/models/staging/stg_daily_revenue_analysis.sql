{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'daily_revenue_analysis') }}
