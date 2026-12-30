# GrowthIQ — Product Strategy and Recommendations

## 1. Executive Summary

GrowthIQ analyses historical e-commerce customer
behaviour to identify opportunities for improving
conversion, retention and revenue.

The full dataset contains:

- 4,295,584 events
- 5,692 purchase events
- $362,165 recorded revenue

Detailed engagement and diagnostic analysis uses
a sampled dataset of:

- 168,943 events
- 10,905 distinct users
- 92 days of activity

## 2. North Star Metric

Recommended North Star Metric:

Weekly Unique Purchasing Users

Supporting metrics:

- Weekly active users
- Product-view-to-cart conversion
- Checkout conversion
- Repeat purchase rate
- Revenue per purchasing user

This metric is proposed for future monitoring.

## 3. AARRR Framework

| Stage | Proposed KPI |
|---|---|
| Acquisition | Acquired users by source |
| Activation | Users reaching their first product view |
| Retention | Returning users and cohort retention |
| Revenue | Purchase conversion and recorded revenue |
| Referral | Users acquired through a referral programme |

Referral programme measurement requires
additional tracking not available in this dataset.

## 4. Key Finding 1 — Desktop Conversion

Desktop view-to-cart conversion: 16.29%.

Mobile view-to-cart conversion: 20.16%.

Desktop accounts for 1,526 of the 2,565
sampled dropped sessions.

Hypotheses to investigate:

- Product page layout friction
- Add-to-cart button visibility
- Product information clarity
- Browser compatibility
- Differences in user intent

Recommendations:

- Conduct a desktop usability review.
- Audit desktop add-to-cart event tracking.
- Test an improved CTA design.
- Monitor purchase conversion as a guardrail.

## 5. Key Finding 2 — Organic Acquisition

Google organic conversion: 15.95%.

Google organic dropped sessions: 817.

Recommendations:

- Investigate landing page relevance.
- Segment users by landing page and device.
- Review product discovery experience.
- Test improvements to landing page content.

Acquisition source describes original user
acquisition, not necessarily session attribution.

## 6. Key Finding 3 — Retention Opportunity

The customer sample contains 152 purchasing users.

58 customers are classified as at-risk valuable
customers using illustrative RFM rules.

Their historical purchase revenue is $8,599,
representing approximately 69.4% of segmented
customer revenue.

Recommendations:

- Test personalised re-engagement campaigns.
- Introduce relevant repeat-purchase incentives.
- Use a randomised holdout group.
- Measure incremental repeat purchases and revenue.

The at-risk designation is a segmentation heuristic,
not a validated churn prediction.

## 7. Key Finding 4 — User Engagement

Average DAU: 141.21 sampled users.

Average DAU/rolling-30-day MAU stickiness: 3.92%.

Recommendations:

- Improve product discovery.
- Test personalised recommendations.
- Investigate repeat visit patterns.
- Track meaningful engagement beyond page views.

The observed stickiness should be interpreted
in the context of e-commerce purchase frequency.

## 8. Experimentation Strategy

Proposed experiment:

Add to Cart CTA Optimisation.

A simulated experiment produced:

- Control conversion: 18.67%
- Treatment conversion: 20.50%
- Relative uplift: 9.80%
- P-value: 0.001112

These simulated results demonstrate statistical
analysis and are not actual product impact.

Conduct a real randomised experiment before
deciding whether to release the proposed change.

## 9. Recommended Product Roadmap

Priority 1:
Audit desktop funnel instrumentation and usability.

Priority 2:
Test desktop add-to-cart CTA improvements.

Priority 3:
Launch a controlled retention experiment for
high-value inactive customers.

Priority 4:
Investigate organic acquisition and landing pages.

Priority 5:
Develop engagement and repeat purchase features.

## 10. Measurement and Guardrails

Primary metrics:

- Weekly unique purchasing users
- View-to-cart conversion
- Repeat purchase rate
- Revenue per purchasing user

Guardrails:

- Checkout errors
- Refunds
- Page latency
- Customer complaints
- Profit margin where available

## 11. Limitations

- Historical dataset from November 2020 to January 2021.
- Behaviour diagnostics use a user-level sample.
- Purchase events are not necessarily distinct orders.
- Observational analysis does not establish causation.
- RFM segments do not prove customer churn.
- A/B testing uses simulated data.
- Additional instrumentation is required for
  detailed product-level and referral measurement.