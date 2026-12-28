{{ config(materialized='view') }}

SELECT
    country,
    total_events,
    unique_users,
    purchase_events,
    revenue_usd

FROM {{ ref('stg_geographic_performance') }}
