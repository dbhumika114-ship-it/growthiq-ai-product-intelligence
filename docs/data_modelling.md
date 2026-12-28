
# GrowthIQ — Data Modelling Architecture

## 1. Overview

GrowthIQ implements a multi-layer PostgreSQL analytics
architecture to transform GA4 e-commerce data into
business-ready analytical models.

## 2. Dataset Summary

- Total events: 4,295,584
- Total purchase events: 5,692
- Total revenue: $362,165
- Total sessions: 360,129
- Staging tables: 11
- Intermediate views: 8
- Analytics views: 10
- Total database objects: 29

## 3. Data Architecture

Google BigQuery
    ↓
Python ETL Pipeline
    ↓
PostgreSQL Staging Layer
    ↓
Intermediate Transformation Layer
    ↓
Analytics Data Marts
    ↓
Business Intelligence and AI Applications (planned)

## 4. Staging Layer

Schema: staging

The staging layer stores extracted analytical datasets
from Google BigQuery.

Tables:

- cohort_retention_analysis
- conversion_funnel
- daily_revenue_analysis
- dataset_profile
- device_performance
- event_frequency
- geographic_performance
- product_data_quality_check
- product_performance_analysis
- session_funnel_analysis
- traffic_acquisition_analysis

## 5. Intermediate Layer

Schema: intermediate

The intermediate layer provides structured
transformations and reusable analytical logic.

Responsibilities:

- Standardise analytical datasets
- Prepare business metrics
- Classify acquisition channels
- Identify product tracking issues
- Support downstream analytics views

## 6. Analytics Layer

Schema: analytics

| Data Mart | Granularity |
|---|---|
| mart_event_summary | Overall event summary |
| mart_event_performance | Event type |
| mart_conversion_funnel | Funnel stage |
| mart_customer_retention | Cohort month and activity period |
| mart_revenue_performance | Date |
| mart_traffic_acquisition | Acquisition source and medium |
| mart_device_performance | Device category |
| mart_geographic_performance | Country |
| mart_product_performance | Product record |
| mart_product_data_quality | Event type |

## 7. SQL Techniques Implemented

- Common Table Expressions (CTEs)
- Window functions
- DENSE_RANK()
- LAG()
- Aggregate functions
- CASE expressions
- NULLIF()
- Conditional calculations
- Cumulative revenue analysis
- Rolling revenue averages
- Cohort retention analysis
- ABC product classification
- Cross-mart reconciliation

## 8. Data Quality Framework

Validation script:

sql/tests/01_data_quality_validation.sql

Validation checks:

- Database object inventory
- Duplicate record detection
- Missing value checks
- Invalid metric detection
- Revenue contribution validation
- Cross-mart reconciliation
- Product tracking coverage
- Customer retention consistency

## 9. Verified Reconciliation Results

| Metric | Device Mart | Revenue Mart |
|---|---:|---:|
| Total events | 4295584 | 4295584 |
| Purchase events | 5692 | 5692 |
| Revenue USD | 362165 | 362165 |

All three cross-mart reconciliation checks matched.

## 10. Known Data Limitations

- Product view events have incomplete item information.
- Product conversion rates are excluded due to
  unreliable product view tracking.
- Approximately 37.35% of view_item events lack items.
- 450 purchase events lack valid product identifiers.
- Geographic analysis contains only 10 countries.
- Product analysis contains only 20 product records.
- Unique user counts across dimensions are not
  necessarily additive.
- Purchase events are not necessarily unique orders.
- Marketing spend is unavailable for CAC and ROAS.
- ABC and channel classification rules are custom
  analytical definitions.

## 11. Next Development Phase

- dbt integration
- Automated transformation testing
- Data lineage and documentation
- Advanced customer analytics
- Tableau dashboards
- Machine learning
- Generative AI and RAG
- Streamlit application
