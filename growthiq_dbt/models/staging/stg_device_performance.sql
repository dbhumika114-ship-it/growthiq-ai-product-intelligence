{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'device_performance') }}
