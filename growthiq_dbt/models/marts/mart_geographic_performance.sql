{{ config(materialized='view') }}

SELECT
    country,
    total_events,
    unique_users,
    purchase_events,
    revenue_usd,

    -- Customer engagement
    ROUND(
        total_events::numeric
        / NULLIF(unique_users, 0),
        2
    ) AS events_per_user,

    -- Purchase intensity
    ROUND(
        purchase_events * 100.0
        / NULLIF(unique_users, 0),
        2
    ) AS purchase_events_per_100_users,

    -- Revenue per user
    ROUND(
        revenue_usd
        / NULLIF(unique_users, 0),
        2
    ) AS revenue_per_user,

    -- Revenue per purchase event
    ROUND(
        revenue_usd
        / NULLIF(purchase_events, 0),
        2
    ) AS revenue_per_purchase_event,

    -- Event contribution among included countries
    ROUND(
        total_events * 100.0
        / NULLIF(SUM(total_events) OVER (), 0),
        2
    ) AS event_contribution_pct,

    -- Share of summed country-level user counts
    ROUND(
        unique_users * 100.0
        / NULLIF(SUM(unique_users) OVER (), 0),
        2
    ) AS country_user_count_share_pct,

    -- Purchase contribution among included countries
    ROUND(
        purchase_events * 100.0
        / NULLIF(SUM(purchase_events) OVER (), 0),
        2
    ) AS purchase_contribution_pct,

    -- Revenue contribution among included countries
    ROUND(
        revenue_usd * 100.0
        / NULLIF(SUM(revenue_usd) OVER (), 0),
        2
    ) AS revenue_contribution_pct,

    -- Revenue ranking
    DENSE_RANK() OVER (
        ORDER BY revenue_usd DESC NULLS LAST
    ) AS revenue_rank,

    -- User ranking
    DENSE_RANK() OVER (
        ORDER BY unique_users DESC NULLS LAST
    ) AS user_rank,

    -- Purchase intensity ranking
    DENSE_RANK() OVER (
        ORDER BY
            purchase_events::numeric
            / NULLIF(unique_users, 0)
            DESC NULLS LAST
    ) AS purchase_intensity_rank,

    -- Revenue efficiency ranking
    DENSE_RANK() OVER (
        ORDER BY
            revenue_usd
            / NULLIF(unique_users, 0)
            DESC NULLS LAST
    ) AS revenue_efficiency_rank

FROM {{ ref('int_geographic_performance') }}
