{{ config(materialized='view') }}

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

    FROM {{ ref('int_product_performance') }}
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

FROM product_metrics
