{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'session_funnel_analysis') }}
