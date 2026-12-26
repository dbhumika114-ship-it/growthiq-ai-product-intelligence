SELECT
    COALESCE(
        traffic_source.source, 'Unknown'
    ) AS acquisition_source,

    COALESCE(
        traffic_source.medium, 'Unknown'
    ) AS acquisition_medium,

    COUNT(DISTINCT user_pseudo_id) AS total_users,

    COUNT(DISTINCT CASE
        WHEN event_name = 'purchase'
        THEN user_pseudo_id
    END) AS purchasing_users,

    COUNTIF(event_name = 'purchase')
        AS purchase_events,

    ROUND(
        SUM(
            CASE
                WHEN event_name = 'purchase'
                THEN COALESCE(
                    ecommerce.purchase_revenue_in_usd, 0
                )
                ELSE 0
            END
        ), 2
    ) AS revenue_usd,

    ROUND(
        SAFE_DIVIDE(
            COUNT(DISTINCT CASE
                WHEN event_name = 'purchase'
                THEN user_pseudo_id
            END),
            COUNT(DISTINCT user_pseudo_id)
        ) * 100, 2
    ) AS conversion_rate_pct

FROM
    `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`

WHERE
    _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'

GROUP BY
    acquisition_source,
    acquisition_medium

ORDER BY revenue_usd DESC;