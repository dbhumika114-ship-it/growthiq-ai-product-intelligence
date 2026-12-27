
-- =====================================================
-- GrowthIQ: Device Performance Data Mart
-- Purpose: Analyse customer behaviour and revenue
-- across desktop, mobile and tablet devices
-- =====================================================


-- 1. Intermediate Layer

CREATE OR REPLACE VIEW intermediate.int_device_performance AS

SELECT
    device_category,
    total_events,
    unique_users,
    purchase_events,
    revenue_usd

FROM staging.device_performance;


-- 2. Analytics Layer

CREATE OR REPLACE VIEW analytics.mart_device_performance AS

SELECT
    device_category,
    total_events,
    unique_users,
    purchase_events,
    revenue_usd,

    -- Engagement intensity
    ROUND(
        total_events::numeric
        / NULLIF(unique_users, 0),
        2
    ) AS events_per_user,

    -- Purchase events per 100 users
    ROUND(
        purchase_events * 100.0
        / NULLIF(unique_users, 0),
        2
    ) AS purchase_events_per_100_users,

    -- Purchase event percentage
    ROUND(
        purchase_events * 100.0
        / NULLIF(total_events, 0),
        2
    ) AS purchase_event_share_pct,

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

    -- Event contribution
    ROUND(
        total_events * 100.0
        / NULLIF(SUM(total_events) OVER (), 0),
        2
    ) AS event_contribution_pct,

    -- Share of summed device-level user counts
    ROUND(
        unique_users * 100.0
        / NULLIF(SUM(unique_users) OVER (), 0),
        2
    ) AS device_user_count_share_pct,

    -- Purchase contribution
    ROUND(
        purchase_events * 100.0
        / NULLIF(SUM(purchase_events) OVER (), 0),
        2
    ) AS purchase_contribution_pct,

    -- Revenue contribution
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
    ) AS purchase_intensity_rank

FROM intermediate.int_device_performance;

