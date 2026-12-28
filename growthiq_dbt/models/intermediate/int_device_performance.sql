{{ config(materialized='view') }}

SELECT
    device_category,
    total_events,
    unique_users,
    purchase_events,
    revenue_usd

FROM {{ ref('stg_device_performance') }}
