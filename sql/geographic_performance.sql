-- Reconstructed country-level revenue query; top 10 countries by recorded revenue.
SELECT
    geo.country AS country,
    COUNT(*) AS total_events,
    COUNT(DISTINCT user_pseudo_id) AS unique_users,
    COUNTIF(event_name = 'purchase') AS purchase_events,
    ROUND(SUM(CASE WHEN event_name = 'purchase'
        THEN COALESCE(ecommerce.purchase_revenue_in_usd, 0)
        ELSE 0 END), 2) AS revenue_usd
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
GROUP BY country
ORDER BY revenue_usd DESC
LIMIT 10;
