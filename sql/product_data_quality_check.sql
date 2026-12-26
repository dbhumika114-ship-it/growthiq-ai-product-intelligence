SELECT
    event_name,
    COUNT(*) AS total_events,
    COUNTIF(ARRAY_LENGTH(items) > 0) AS events_with_items,
    COUNTIF(COALESCE(ARRAY_LENGTH(items), 0) = 0) AS events_without_items,
    COUNTIF(
        EXISTS (
            SELECT 1
            FROM UNNEST(items) AS item
            WHERE item.item_id IS NOT NULL
                AND item.item_id NOT IN ('', '(not set)')
        )
    ) AS events_with_valid_product_id
FROM
    `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE
    _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
    AND event_name IN ('view_item', 'add_to_cart', 'purchase')
GROUP BY event_name
ORDER BY total_events DESC;
