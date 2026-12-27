-- GrowthIQ: Customer Retention Data Mart

CREATE OR REPLACE VIEW intermediate.int_customer_retention AS
SELECT
    cohort_month,
    month_number,
    cohort_size,
    active_users,
    retention_rate_pct
FROM staging.cohort_retention_analysis;


CREATE OR REPLACE VIEW analytics.mart_customer_retention AS

SELECT
    cohort_month,

    TO_CHAR(cohort_month, 'Mon YYYY')
        AS cohort_label,

    month_number,

    cohort_month + month_number * INTERVAL '1 month'
        AS activity_month,

    cohort_size,

    active_users,

    cohort_size - active_users
        AS inactive_users,

    ROUND(
        100.0 * active_users /
        NULLIF(cohort_size, 0), 2
    ) AS retention_rate_pct,

    ROUND(
        100.0 * (cohort_size - active_users) /
        NULLIF(cohort_size, 0), 2
    ) AS inactivity_rate_pct,

    ROUND(
        100.0 * active_users /
        NULLIF(cohort_size, 0), 2
    ) - LAG(
        ROUND(
            100.0 * active_users /
            NULLIF(cohort_size, 0), 2
        )
    ) OVER (
        PARTITION BY cohort_month
        ORDER BY month_number
    ) AS retention_change_pp

FROM intermediate.int_customer_retention;