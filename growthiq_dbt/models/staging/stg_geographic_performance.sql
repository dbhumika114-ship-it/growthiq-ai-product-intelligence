{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'geographic_performance') }}
