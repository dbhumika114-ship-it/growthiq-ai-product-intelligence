{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'product_performance_analysis') }}
