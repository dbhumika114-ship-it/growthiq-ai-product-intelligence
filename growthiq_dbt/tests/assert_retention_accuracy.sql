SELECT
    COALESCE(s.date, m.date) AS date,

    s.total_events AS source_events,
    m.total_events AS mart_events,

    s.purchase_events AS source_purchases,
    m.purchase_events AS mart_purchases,

    s.revenue_usd AS source_revenue,
    m.revenue_usd AS mart_revenue

FROM staging.daily_revenue_analysis AS s

FULL OUTER JOIN
    {{ ref('mart_revenue_performance') }} AS m

    ON s.date = m.date

WHERE s.date IS NULL

   OR m.date IS NULL

   OR s.total_events IS DISTINCT FROM m.total_events

   OR s.purchase_events IS DISTINCT FROM m.purchase_events

   OR s.revenue_usd IS DISTINCT FROM m.revenue_usd