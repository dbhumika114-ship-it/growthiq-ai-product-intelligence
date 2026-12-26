-- Independent stage counts, not an ordered funnel.
SELECT
    COUNT(DISTINCT user_pseudo_id) AS total_users,
    COUNT(DISTINCT CASE
        WHEN event_name = 'view_item'
        THEN user_pseudo_id
    END) AS product_viewers,
    COUNT(DISTINCT CASE
        WHEN event_name = 'add_to_cart'
        THEN user_pseudo_id
    END) AS cart_users,
    COUNT(DISTINCT CASE
        WHEN event_name = 'begin_checkout'
        THEN user_pseudo_id
    END) AS checkout_users,
    COUNT(DISTINCT CASE
        WHEN event_name = 'purchase'
        THEN user_pseudo_id
    END) AS purchasing_users
FROM
    `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE
    _TABLE_SUFFIX BETWEEN '20201101' AND '20210131';
