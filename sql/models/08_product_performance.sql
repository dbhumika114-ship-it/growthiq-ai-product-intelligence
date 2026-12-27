
-- =====================================================
-- GrowthIQ: Product Performance Data Mart
-- Purpose: Product sales, revenue, ranking,
-- ABC classification and tracking quality
-- =====================================================


-- 1. Intermediate Layer

CREATE OR REPLACE VIEW intermediate.int_product_performance AS

SELECT
    product_id,
    product_name,
    product_category,
    product_views,
    cart_additions,
    purchasing_users,
    units_sold,
    revenue_usd,

    CASE
        WHEN product_views IS NULL
            THEN 'Missing View Data'
        WHEN product_views = 0
             AND purchasing_users > 0
            THEN 'Zero Views With Purchases'
        WHEN product_views = 0
             AND cart_additions > 0
            THEN 'Zero Views With Cart Additions'
        WHEN product_views = 0
            THEN 'No Recorded Views'
        ELSE 'Views Available - Unvalidated'
    END AS data_quality_flag

FROM staging.product_performance_analysis;


-- 2. Analytics Layer

CREATE OR REPLACE VIEW analytics.mart_product_performance AS

WITH product_metrics AS (

    SELECT
        *,

        -- Average selling price
        ROUND(
            revenue_usd
            / NULLIF(units_sold, 0),
            2
        ) AS average_selling_price,

        -- Revenue per purchasing user
        ROUND(
            revenue_usd
            / NULLIF(purchasing_users, 0),
            2
        ) AS revenue_per_purchasing_user,

        -- Units per purchasing user
        ROUND(
            units_sold::numeric
            / NULLIF(purchasing_users, 0),
            2
        ) AS units_per_purchasing_user,

        -- Revenue contribution
        ROUND(
            revenue_usd * 100.0
            / NULLIF(SUM(revenue_usd) OVER (), 0),
            2
        ) AS revenue_contribution_pct,

        -- Unit sales contribution
        ROUND(
            units_sold * 100.0
            / NULLIF(SUM(units_sold) OVER (), 0),
            2
        ) AS units_contribution_pct,

        -- Revenue ranking
        DENSE_RANK() OVER (
            ORDER BY revenue_usd DESC NULLS LAST
        ) AS revenue_rank,

        -- Unit sales ranking
        DENSE_RANK() OVER (
            ORDER BY units_sold DESC NULLS LAST
        ) AS sales_rank,

        -- Category revenue ranking
        DENSE_RANK() OVER (
            PARTITION BY product_category
            ORDER BY revenue_usd DESC NULLS LAST
        ) AS category_revenue_rank,

        -- Cumulative revenue contribution
        SUM(revenue_usd) OVER (
            ORDER BY revenue_usd DESC NULLS LAST,
                     product_id,
                     product_name,
                     product_category
            ROWS BETWEEN UNBOUNDED PRECEDING
                     AND CURRENT ROW
        ) * 100.0
        / NULLIF(SUM(revenue_usd) OVER (), 0)
        AS cumulative_revenue_pct

    FROM intermediate.int_product_performance
)

SELECT
    *,

    -- ABC classification
    CASE
        WHEN cumulative_revenue_pct IS NULL
            THEN 'Unclassified'
        WHEN cumulative_revenue_pct <= 80
            THEN 'A - High Value'
        WHEN cumulative_revenue_pct <= 95
            THEN 'B - Medium Value'
        ELSE 'C - Lower Value'
    END AS abc_classification

FROM product_metrics;


-- 3. Product Tracking Quality Data Mart

CREATE OR REPLACE VIEW analytics.mart_product_data_quality AS

SELECT
    event_name,
    total_events,
    events_with_items,
    events_without_items,
    events_with_valid_product_id,

    total_events - events_with_valid_product_id
        AS events_without_valid_product_id,

    ROUND(
        events_with_items * 100.0
        / NULLIF(total_events, 0),
        2
    ) AS item_coverage_pct,

    ROUND(
        events_without_items * 100.0
        / NULLIF(total_events, 0),
        2
    ) AS missing_item_pct,

    ROUND(
        events_with_valid_product_id * 100.0
        / NULLIF(total_events, 0),
        2
    ) AS valid_product_id_pct,

    CASE
        WHEN total_events IS NULL
          OR total_events = 0
          OR events_with_valid_product_id IS NULL
            THEN 'Unknown'
        WHEN events_with_valid_product_id * 100.0
             / NULLIF(total_events, 0) >= 95
            THEN 'Good'
        WHEN events_with_valid_product_id * 100.0
             / NULLIF(total_events, 0) >= 80
            THEN 'Needs Improvement'
        ELSE 'Poor'
    END AS tracking_quality_status

FROM staging.product_data_quality_check;

