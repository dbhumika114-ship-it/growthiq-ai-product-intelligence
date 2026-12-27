
-- =====================================================
-- GrowthIQ: Traffic Acquisition Data Mart
-- Purpose: Evaluate acquisition and revenue performance
-- =====================================================

-- 1. Intermediate Layer

CREATE OR REPLACE VIEW intermediate.int_traffic_acquisition AS

SELECT
    acquisition_source,
    acquisition_medium,

    CASE
        WHEN acquisition_source = '(data deleted)'
          OR acquisition_medium = '(data deleted)'
            THEN 'Data Unavailable'
        WHEN acquisition_source = '(direct)'
            THEN 'Direct'
        WHEN acquisition_medium = 'organic'
            THEN 'Organic Search'
        WHEN acquisition_medium IN ('cpc', 'ppc', 'paidsearch')
            THEN 'Paid Search'
        WHEN acquisition_medium = 'referral'
            THEN 'Referral'
        WHEN acquisition_medium = 'email'
            THEN 'Email'
        WHEN acquisition_medium = 'social'
            THEN 'Social Media'
        ELSE 'Other'
    END AS channel_group,

    total_users,
    purchasing_users,
    purchase_events,
    revenue_usd,
    conversion_rate_pct

FROM staging.traffic_acquisition_analysis;


-- 2. Analytics Layer

CREATE OR REPLACE VIEW analytics.mart_traffic_acquisition AS

SELECT
    acquisition_source,
    acquisition_medium,
    channel_group,

    total_users,
    purchasing_users,
    purchase_events,
    revenue_usd,

    conversion_rate_pct AS source_conversion_rate_pct,

    ROUND(
        purchasing_users * 100.0
        / NULLIF(total_users, 0),
        2
    ) AS user_conversion_rate_pct,

    total_users - purchasing_users
        AS non_purchasing_users,

    ROUND(
        revenue_usd
        / NULLIF(total_users, 0),
        2
    ) AS revenue_per_user,

    ROUND(
        revenue_usd
        / NULLIF(purchasing_users, 0),
        2
    ) AS revenue_per_purchasing_user,

    ROUND(
        revenue_usd
        / NULLIF(purchase_events, 0),
        2
    ) AS revenue_per_purchase_event,

    ROUND(
        revenue_usd * 100.0
        / NULLIF(SUM(revenue_usd) OVER (), 0),
        2
    ) AS revenue_contribution_pct,

    DENSE_RANK() OVER (
        ORDER BY revenue_usd DESC NULLS LAST
    ) AS revenue_rank,

    DENSE_RANK() OVER (
        ORDER BY total_users DESC NULLS LAST
    ) AS traffic_rank,

    DENSE_RANK() OVER (
        ORDER BY
            purchasing_users * 100.0
            / NULLIF(total_users, 0) DESC NULLS LAST
    ) AS conversion_rank

FROM intermediate.int_traffic_acquisition;
