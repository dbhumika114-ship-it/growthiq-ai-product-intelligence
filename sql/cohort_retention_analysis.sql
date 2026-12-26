WITH monthly_activity AS (

    SELECT DISTINCT
        user_pseudo_id,

        DATE_TRUNC(
            PARSE_DATE('%Y%m%d', event_date),
            MONTH
        ) AS activity_month

    FROM
        `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`

    WHERE
        _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
        AND user_pseudo_id IS NOT NULL
),

first_seen AS (

    SELECT
        user_pseudo_id,
        MIN(activity_month) AS cohort_month

    FROM monthly_activity

    GROUP BY user_pseudo_id
),

cohort_sizes AS (

    SELECT
        cohort_month,
        COUNT(*) AS cohort_size

    FROM first_seen

    GROUP BY cohort_month
),

cohort_activity AS (

    SELECT
        f.cohort_month,

        DATE_DIFF(
            m.activity_month,
            f.cohort_month,
            MONTH
        ) AS month_number,

        COUNT(DISTINCT m.user_pseudo_id)
            AS active_users

    FROM monthly_activity AS m

    INNER JOIN first_seen AS f
        ON m.user_pseudo_id = f.user_pseudo_id

    GROUP BY
        f.cohort_month,
        month_number
)

SELECT
    a.cohort_month,
    a.month_number,
    s.cohort_size,
    a.active_users,

    ROUND(
        SAFE_DIVIDE(
            a.active_users,
            s.cohort_size
        ) * 100, 2
    ) AS retention_rate_pct

FROM cohort_activity AS a

INNER JOIN cohort_sizes AS s
    ON a.cohort_month = s.cohort_month

ORDER BY
    a.cohort_month,
    a.month_number;