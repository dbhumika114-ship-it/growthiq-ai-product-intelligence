{{ config(materialized='view') }}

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

FROM {{ ref('stg_product_performance_analysis') }}
