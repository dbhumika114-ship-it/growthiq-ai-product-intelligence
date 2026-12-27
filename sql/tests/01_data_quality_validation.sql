
-- =====================================================
-- GrowthIQ: Consolidated Data Quality Validation
-- Purpose: Validate database structure, completeness,
-- uniqueness, consistency and metric accuracy
-- =====================================================


-- TEST 1: Database architecture

SELECT
    table_schema,
    table_type,
    COUNT(*) AS total_objects
FROM information_schema.tables
WHERE table_schema IN (
    'staging',
    'intermediate',
    'analytics'
)
GROUP BY table_schema, table_type
ORDER BY table_schema;


-- TEST 2: Cross-mart reconciliation

WITH device AS (
    SELECT
        SUM(total_events) AS events,
        SUM(purchase_events) AS purchases,
        SUM(revenue_usd) AS revenue
    FROM analytics.mart_device_performance
),

daily AS (
    SELECT
        SUM(total_events) AS events,
        SUM(purchase_events) AS purchases,
        SUM(revenue_usd) AS revenue
    FROM analytics.mart_revenue_performance
)

SELECT
    'Total Events' AS test_name,
    device.events AS actual_value,
    daily.events AS expected_value,
    CASE
        WHEN device.events = daily.events
            THEN 'PASS'
        ELSE 'FAIL'
    END AS test_status
FROM device CROSS JOIN daily

UNION ALL

SELECT
    'Purchase Events',
    device.purchases,
    daily.purchases,
    CASE
        WHEN device.purchases = daily.purchases
            THEN 'PASS'
        ELSE 'FAIL'
    END
FROM device CROSS JOIN daily

UNION ALL

SELECT
    'Total Revenue',
    device.revenue,
    daily.revenue,
    CASE
        WHEN device.revenue = daily.revenue
            THEN 'PASS'
        ELSE 'FAIL'
    END
FROM device CROSS JOIN daily;


-- TEST 3: Duplicate daily revenue dates

SELECT
    date,
    COUNT(*) AS record_count
FROM analytics.mart_revenue_performance
GROUP BY date
HAVING COUNT(*) > 1;


-- TEST 4: Duplicate device categories

SELECT
    device_category,
    COUNT(*) AS record_count
FROM analytics.mart_device_performance
GROUP BY device_category
HAVING COUNT(*) > 1;


-- TEST 5: Duplicate geographic records

SELECT
    country,
    COUNT(*) AS record_count
FROM analytics.mart_geographic_performance
GROUP BY country
HAVING COUNT(*) > 1;


-- TEST 6: Duplicate acquisition records

SELECT
    acquisition_source,
    acquisition_medium,
    COUNT(*) AS record_count
FROM analytics.mart_traffic_acquisition
GROUP BY acquisition_source, acquisition_medium
HAVING COUNT(*) > 1;


-- TEST 7: Duplicate product identifiers

SELECT
    product_id,
    COUNT(*) AS record_count
FROM analytics.mart_product_performance
GROUP BY product_id
HAVING COUNT(*) > 1;


-- TEST 8: Invalid customer retention metrics

SELECT *
FROM staging.cohort_retention_analysis
WHERE cohort_month IS NULL
   OR month_number IS NULL
   OR cohort_size IS NULL
   OR active_users IS NULL
   OR retention_rate_pct IS NULL
   OR month_number < 0
   OR cohort_size < 0
   OR active_users < 0
   OR active_users > cohort_size
   OR retention_rate_pct < 0
   OR retention_rate_pct > 100;


-- TEST 9: Invalid acquisition conversion metrics

SELECT *
FROM analytics.mart_traffic_acquisition
WHERE total_users IS NULL
   OR purchasing_users IS NULL
   OR total_users < 0
   OR purchasing_users < 0
   OR purchasing_users > total_users
   OR user_conversion_rate_pct < 0
   OR user_conversion_rate_pct > 100;


-- TEST 10: Revenue contribution validation

WITH contribution_checks AS (

    SELECT
        'Device Revenue Share' AS test_name,
        SUM(revenue_contribution_pct) AS total_share
    FROM analytics.mart_device_performance

    UNION ALL

    SELECT
        'Geographic Revenue Share',
        SUM(revenue_contribution_pct)
    FROM analytics.mart_geographic_performance

    UNION ALL

    SELECT
        'Product Revenue Share',
        SUM(revenue_contribution_pct)
    FROM analytics.mart_product_performance

    UNION ALL

    SELECT
        'Acquisition Revenue Share',
        SUM(revenue_contribution_pct)
    FROM analytics.mart_traffic_acquisition
)

SELECT
    test_name,
    total_share,
    CASE
        WHEN ABS(total_share - 100) <= 0.5
            THEN 'PASS'
        ELSE 'FAIL'
    END AS test_status
FROM contribution_checks;


-- TEST 11: Product tracking count consistency

SELECT *
FROM analytics.mart_product_data_quality
WHERE total_events IS NULL
   OR events_with_items IS NULL
   OR events_without_items IS NULL
   OR events_with_valid_product_id IS NULL
   OR total_events < 0
   OR events_with_items < 0
   OR events_without_items < 0
   OR events_with_valid_product_id < 0
   OR events_with_items + events_without_items
      <> total_events
   OR events_with_valid_product_id
      > events_with_items;


-- TEST 12: Known product tracking limitation
-- This is a monitoring query, not a zero-row test.

SELECT
    COUNT(*) AS affected_product_records,
    SUM(revenue_usd) AS affected_product_revenue
FROM analytics.mart_product_performance
WHERE product_views = 0
  AND purchasing_users > 0;


-- TEST 13: Product tracking coverage report

SELECT
    event_name,
    total_events,
    item_coverage_pct,
    valid_product_id_pct,
    tracking_quality_status
FROM analytics.mart_product_data_quality
ORDER BY valid_product_id_pct DESC;


-- TEST 14: Final analytics inventory

SELECT
    table_schema,
    table_name
FROM information_schema.views
WHERE table_schema IN (
    'intermediate',
    'analytics'
)
ORDER BY table_schema, table_name;
