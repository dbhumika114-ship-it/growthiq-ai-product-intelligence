import csv
import math

from pathlib import Path
from statistics import NormalDist


OUTPUT_DIR = (
    Path(__file__).resolve().parents[1]
    / "outputs/experiments"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Simulated experiment results

control_users = 10000
control_conversions = 1867

treatment_users = 10000
treatment_conversions = 2050

alpha = 0.05

# Conversion rates

p_control = control_conversions / control_users

p_treatment = (
    treatment_conversions / treatment_users
)

absolute_uplift = p_treatment - p_control

relative_uplift = (
    absolute_uplift / p_control
) * 100

# Two-proportion Z-test

p_pooled = (
    control_conversions + treatment_conversions
) / (
    control_users + treatment_users
)

standard_error = math.sqrt(
    p_pooled * (1 - p_pooled) * (
        1 / control_users + 1 / treatment_users
    )
)

z_score = absolute_uplift / standard_error

normal = NormalDist()

p_value = 2 * (
    1 - normal.cdf(abs(z_score))
)

# 95% confidence interval for absolute uplift

se_unpooled = math.sqrt(
    p_control * (1 - p_control) / control_users
    + p_treatment * (1 - p_treatment) / treatment_users
)

critical_value = normal.inv_cdf(1 - alpha / 2)

ci_lower = (
    absolute_uplift - critical_value * se_unpooled
)

ci_upper = (
    absolute_uplift + critical_value * se_unpooled
)

significant = p_value < alpha

# Display experiment results

print("\nGROWTHIQ - A/B TEST ANALYSIS")
print("Data type: SIMULATED EXPERIMENT")
print("-" * 45)

print(f"Control users: {control_users:,}")
print(f"Treatment users: {treatment_users:,}")

print(f"Control conversion: {p_control:.2%}")
print(f"Treatment conversion: {p_treatment:.2%}")

print(
    f"Absolute uplift: "
    f"{absolute_uplift * 100:.2f} percentage points"
)

print(f"Relative uplift: {relative_uplift:.2f}%")

print(f"Z-score: {z_score:.4f}")
print(f"P-value: {p_value:.6f}")

print(
    f"95% confidence interval: "
    f"{ci_lower * 100:.2f} to "
    f"{ci_upper * 100:.2f} percentage points"
)

print(f"Statistically significant: {significant}")

if significant and absolute_uplift > 0:
    print(
        "Recommendation: Validate the hypothesis "
        "with a real randomized experiment."
    )
else:
    print(
        "Recommendation: Insufficient evidence "
        "of positive uplift."
    )

# Save results

results = {
    "experiment": "Add to Cart CTA Optimisation",
    "data_type": "simulated",
    "control_users": control_users,
    "control_conversions": control_conversions,
    "treatment_users": treatment_users,
    "treatment_conversions": treatment_conversions,
    "control_conversion_rate_pct": round(p_control * 100, 4),
    "treatment_conversion_rate_pct": round(p_treatment * 100, 4),
    "absolute_uplift_pp": round(absolute_uplift * 100, 4),
    "relative_uplift_pct": round(relative_uplift, 4),
    "z_score": round(z_score, 4),
    "p_value": round(p_value, 6),
    "ci_lower_pp": round(ci_lower * 100, 4),
    "ci_upper_pp": round(ci_upper * 100, 4),
    "statistically_significant": significant
}

output_file = OUTPUT_DIR / "ab_test_results.csv"

with output_file.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results.keys()
    )

    writer.writeheader()
    writer.writerow(results)

print(f"\nResults saved at: {output_file}")
print("A/B testing analysis completed successfully!")