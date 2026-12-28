{{ config(materialized='view') }}

SELECT *
FROM {{ ref('stg_session_funnel_analysis') }}
