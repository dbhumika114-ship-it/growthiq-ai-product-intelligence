{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'traffic_acquisition_analysis') }}
