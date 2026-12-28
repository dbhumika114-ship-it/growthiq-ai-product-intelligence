{{ config(materialized='view') }}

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

FROM {{ ref('stg_product_data_quality_check') }}
