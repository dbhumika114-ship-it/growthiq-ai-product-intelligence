-- GrowthIQ: Revenue Performance Data Mart

CREATE OR REPLACE VIEW intermediate.int_daily_revenue AS
SELECT
    date,
    total_events,
    unique_users,
    purchase_events,
    revenue_usd
FROM staging.daily_revenue_analysis;


CREATE OR REPLACE VIEW analytics.mart_revenue_performance AS

WITH revenue_metrics AS (
    SELECT
        *,
        LAG(revenue_usd) OVER (
            ORDER BY date
        ) AS previous_day_revenue,

        LAG(date) OVER (
            ORDER BY date
        ) AS previous_date

    FROM intermediate.int_daily_revenue
)

SELECT
    date,

    DATE_TRUNC('month', date)::date
        AS revenue_month,

    TO_CHAR(date, 'Day')
        AS day_of_week,

    total_events,
    unique_users,
    purchase_events,
    revenue_usd,

    ROUND(
        revenue_usd /
        NULLIF(purchase_events, 0), 2
    ) AS revenue_per_purchase,

    ROUND(
        revenue_usd /
        NULLIF(unique_users, 0), 2
    ) AS revenue_per_user,

    previous_day_revenue,

    CASE
        WHEN date - previous_date = 1 THEN
            ROUND(
                100.0 *
                (revenue_usd - previous_day_revenue) /
                NULLIF(previous_day_revenue, 0), 2
            )
    END AS daily_revenue_growth_pct,

    ROUND(
        AVG(revenue_usd) OVER (
            ORDER BY date
            RANGE BETWEEN INTERVAL '6 days' PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS rolling_7day_avg_revenue,

    SUM(revenue_usd) OVER (
        ORDER BY date
        ROWS BETWEEN UNBOUNDED PRECEDING
        AND CURRENT ROW
    ) AS cumulative_revenue,

    ROUND(
        100.0 * revenue_usd /
        NULLIF(SUM(revenue_usd) OVER (), 0), 2
    ) AS revenue_contribution_pct

FROM revenue_metrics;