{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'conversion_funnel') }}
