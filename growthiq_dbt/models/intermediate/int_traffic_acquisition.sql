{{ config(materialized='view') }}

SELECT
    acquisition_source,
    acquisition_medium,

    CASE
        WHEN acquisition_source = '(data deleted)'
          OR acquisition_medium = '(data deleted)'
            THEN 'Data Unavailable'
        WHEN acquisition_source = '(direct)'
            THEN 'Direct'
        WHEN acquisition_medium = 'organic'
            THEN 'Organic Search'
        WHEN acquisition_medium IN ('cpc', 'ppc', 'paidsearch')
            THEN 'Paid Search'
        WHEN acquisition_medium = 'referral'
            THEN 'Referral'
        WHEN acquisition_medium = 'email'
            THEN 'Email'
        WHEN acquisition_medium = 'social'
            THEN 'Social Media'
        ELSE 'Other'
    END AS channel_group,

    total_users,
    purchasing_users,
    purchase_events,
    revenue_usd,
    conversion_rate_pct

FROM {{ ref('stg_traffic_acquisition_analysis') }}
