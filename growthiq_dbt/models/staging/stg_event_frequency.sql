{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'event_frequency') }}
