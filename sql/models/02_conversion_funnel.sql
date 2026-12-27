CREATE OR REPLACE VIEW intermediate.int_session_funnel AS
SELECT *
FROM staging.session_funnel_analysis;

CREATE OR REPLACE VIEW analytics.mart_conversion_funnel AS

WITH funnel AS (
    SELECT 1 AS stage_order,
           'Total Sessions' AS funnel_stage,
           total_sessions AS session_count
    FROM intermediate.int_session_funnel

    UNION ALL

    SELECT 2, 'Product Views', product_view_sessions
    FROM intermediate.int_session_funnel

    UNION ALL

    SELECT 3, 'Add to Cart', cart_sessions
    FROM intermediate.int_session_funnel

    UNION ALL

    SELECT 4, 'Checkout', checkout_sessions
    FROM intermediate.int_session_funnel

    UNION ALL

    SELECT 5, 'Purchase', converted_sessions
    FROM intermediate.int_session_funnel
),

funnel_metrics AS (
    SELECT *,
        LAG(session_count) OVER (
            ORDER BY stage_order
        ) AS previous_stage_sessions,
        FIRST_VALUE(session_count) OVER (
            ORDER BY stage_order
        ) AS initial_sessions
    FROM funnel
)

SELECT
    stage_order,
    funnel_stage,
    session_count,
    ROUND(
        100.0 * session_count /
        NULLIF(initial_sessions, 0), 2
    ) AS overall_conversion_rate,
    ROUND(
        100.0 * session_count /
        NULLIF(previous_stage_sessions, 0), 2
    ) AS stage_conversion_rate,
    previous_stage_sessions - session_count
        AS dropped_sessions,
    ROUND(
        100.0 * (previous_stage_sessions - session_count) /
        NULLIF(previous_stage_sessions, 0), 2
    ) AS drop_off_rate
FROM funnel_metrics;