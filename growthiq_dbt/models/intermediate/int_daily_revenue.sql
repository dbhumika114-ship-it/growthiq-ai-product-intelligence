{{ config(materialized='view') }}

SELECT
    date,
    total_events,
    unique_users,
    purchase_events,
    revenue_usd
FROM {{ ref('stg_daily_revenue_analysis') }}
