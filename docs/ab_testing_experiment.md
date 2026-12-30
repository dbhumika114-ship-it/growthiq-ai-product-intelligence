# GrowthIQ — A/B Testing Case Study

## 1. Business Problem

Historical funnel analysis identified an 81.33%
session-level drop-off between product views and
cart additions.

The objective is to improve add-to-cart conversion
by reducing product page friction.

## 2. Product Hypothesis

Making the Add to Cart button more prominent
may improve conversion among eligible users.

## 3. Experiment Design

- Experiment: Add to Cart CTA Optimisation
- Control: Existing product page
- Treatment: More prominent Add to Cart button
- Randomisation unit: User
- Traffic allocation: 50:50
- Primary metric: Add-to-cart user conversion
- Significance level: 5%
- Statistical power: 80%
- Minimum detectable effect: 2 percentage points

## 4. Sample Size

The hypothetical baseline conversion is 18.67%.

Target conversion: 20.67%.

Required sample size:
- Control: 6,200 users
- Treatment: 6,200 users
- Total: 12,400 users

The baseline is informed by historical session
conversion and must be validated at user level
before launching a real experiment.

## 5. Statistical Hypotheses

H0: There is no difference in conversion rates
between the control and treatment groups.

H1: There is a difference in conversion rates
between the control and treatment groups.

## 6. Simulated Experiment Results

| Metric | Control | Treatment |
|---|---:|---:|
| Users | 10,000 | 10,000 |
| Conversions | 1,867 | 2,050 |
| Conversion Rate | 18.67% | 20.50% |

- Absolute uplift: 1.83 percentage points
- Relative uplift: 9.80%
- Z-score: 3.2607
- P-value: 0.001112
- 95% confidence interval: 0.73–2.93 pp
- Statistical significance: Yes

## 7. Guardrail Metrics

A real experiment must monitor:

- Purchase conversion rate
- Revenue per user
- Page latency
- Checkout abandonment
- Error rate

These guardrail metrics were not measured
in the simulated experiment.

## 8. Product Recommendation

The simulated results demonstrate how a Product
Analyst evaluates an experimental hypothesis.

Before implementing the design change, conduct
a real randomised controlled experiment,
validate tracking and traffic allocation,
and evaluate all guardrail metrics.

## 9. Limitations

The experiment uses simulated data for educational
and portfolio purposes.

The observed uplift is not an actual business
performance improvement.

## 10. Tools Used

- Python
- Statistical hypothesis testing
- Two-proportion Z-test
- Confidence interval estimation
- Statistical power analysis
- CSV reporting
