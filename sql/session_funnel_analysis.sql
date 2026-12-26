-- Strictly ordered session funnel: tied timestamps are excluded.
-- Does not require all stages to refer to the same product.
WITH base_events AS (
    SELECT
        user_pseudo_id,
        event_name,
        event_timestamp,
        (
            SELECT value.int_value
            FROM UNNEST(event_params)
            WHERE key = 'ga_session_id'
            LIMIT 1
        ) AS session_id
    FROM
        `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
    WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
),
sessions AS (
    SELECT
        user_pseudo_id,
        session_id,
        ARRAY_AGG(STRUCT(event_name, event_timestamp)) AS session_events
    FROM base_events
    WHERE session_id IS NOT NULL
        AND user_pseudo_id IS NOT NULL
    GROUP BY user_pseudo_id, session_id
),
product_views AS (
    SELECT *,
        (
            SELECT MIN(e.event_timestamp)
            FROM UNNEST(session_events) AS e
            WHERE e.event_name = 'view_item'
        ) AS view_time
    FROM sessions
),
cart_stage AS (
    SELECT *,
        (
            SELECT MIN(e.event_timestamp)
            FROM UNNEST(session_events) AS e
            WHERE e.event_name = 'add_to_cart'
                AND e.event_timestamp > view_time
        ) AS cart_time
    FROM product_views
),
checkout_stage AS (
    SELECT *,
        (
            SELECT MIN(e.event_timestamp)
            FROM UNNEST(session_events) AS e
            WHERE e.event_name = 'begin_checkout'
                AND e.event_timestamp > cart_time
        ) AS checkout_time
    FROM cart_stage
),
purchase_stage AS (
    SELECT *,
        (
            SELECT MIN(e.event_timestamp)
            FROM UNNEST(session_events) AS e
            WHERE e.event_name = 'purchase'
                AND e.event_timestamp > checkout_time
        ) AS purchase_time
    FROM checkout_stage
)
SELECT
    COUNT(*) AS total_sessions,
    COUNTIF(view_time IS NOT NULL) AS product_view_sessions,
    COUNTIF(cart_time IS NOT NULL) AS cart_sessions,
    COUNTIF(checkout_time IS NOT NULL) AS checkout_sessions,
    COUNTIF(purchase_time IS NOT NULL) AS converted_sessions,
    ROUND(
        SAFE_DIVIDE(COUNTIF(purchase_time IS NOT NULL), COUNT(*)) * 100,
        2
    ) AS ordered_conversion_rate
FROM purchase_stage;
