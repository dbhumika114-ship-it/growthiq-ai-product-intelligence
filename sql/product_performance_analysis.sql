-- Final revised query; view metrics retained for diagnosis, not conversion reporting.
-- See docs/product_data_quality_notes.md.
SELECT
    item.item_id AS product_id,
    MAX(IF(event_name = 'purchase', item.item_name, NULL)) AS product_name,
    MAX(IF(event_name = 'purchase', item.item_category, NULL)) AS product_category,
    COUNTIF(event_name = 'view_item') AS product_views,
    COUNTIF(event_name = 'add_to_cart') AS cart_additions,
    COUNT(DISTINCT CASE
        WHEN event_name = 'purchase'
        THEN user_pseudo_id
    END) AS purchasing_users,
    SUM(
        CASE
            WHEN event_name = 'purchase'
            THEN COALESCE(item.quantity, 0)
            ELSE 0
        END
    ) AS units_sold,
    ROUND(
        SUM(
            CASE
                WHEN event_name = 'purchase'
                THEN COALESCE(item.item_revenue_in_usd, 0)
                ELSE 0
            END
        ), 2
    ) AS revenue_usd
FROM
    `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
CROSS JOIN UNNEST(items) AS item
WHERE
    _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
    AND event_name IN ('view_item', 'add_to_cart', 'purchase')
    AND item.item_id IS NOT NULL
    AND item.item_id NOT IN ('', '(not set)')
GROUP BY product_id
HAVING COUNTIF(event_name = 'purchase') > 0
ORDER BY revenue_usd DESC
LIMIT 20;
