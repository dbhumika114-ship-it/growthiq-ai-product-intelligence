WITH ordered_funnel AS (

    SELECT
        stage_order,
        funnel_stage,
        session_count,

        LAG(session_count) OVER (
            ORDER BY stage_order
        ) AS previous_stage_count

    FROM {{ ref('mart_conversion_funnel') }}

)

SELECT *
FROM ordered_funnel

WHERE session_count < 0

   OR session_count > previous_stage_count