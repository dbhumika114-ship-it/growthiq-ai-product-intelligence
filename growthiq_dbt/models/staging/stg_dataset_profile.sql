{{ config(materialized='view') }}

SELECT *
FROM {{ source('growthiq_raw', 'dataset_profile') }}
