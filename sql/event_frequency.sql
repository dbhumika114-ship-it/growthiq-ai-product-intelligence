-- Reconstructed event frequency query; compare CSV column names before reuse.
SELECT
    event_name,
    COUNT(*) AS total_events
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
GROUP BY event_name
ORDER BY total_events DESC;
