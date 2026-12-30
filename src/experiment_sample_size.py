import math
import csv

from pathlib import Path
from statistics import NormalDist


baseline = 0.1867
minimum_detectable_effect = 0.02

alpha = 0.05
power = 0.80

target = baseline + minimum_detectable_effect
average = (baseline + target) / 2

normal = NormalDist()

z_alpha = normal.inv_cdf(1 - alpha / 2)
z_beta = normal.inv_cdf(power)

numerator = (
    z_alpha * math.sqrt(
        2 * average * (1 - average)
    )
    +
    z_beta * math.sqrt(
        baseline * (1 - baseline)
        + target * (1 - target)
    )
) ** 2

denominator = (
    target - baseline
) ** 2

sample_size_per_group = math.ceil(
    numerator / denominator
)

total_sample_size = sample_size_per_group * 2

print("\nGROWTHIQ - EXPERIMENT SAMPLE SIZE")
print("-" * 45)

print(f"Baseline conversion: {baseline:.2%}")
print(f"Target conversion: {target:.2%}")
print(f"Minimum detectable effect: 2 pp")
print(f"Significance level: {alpha:.0%}")
print(f"Statistical power: {power:.0%}")

print(
    f"Required users per group: "
    f"{sample_size_per_group:,}"
)

print(
    f"Total required users: "
    f"{total_sample_size:,}"
)

output_dir = (
    Path(__file__).resolve().parents[1]
    / "outputs/experiments"
)

output_dir.mkdir(parents=True, exist_ok=True)

results = {
    "baseline_conversion": baseline,
    "target_conversion": target,
    "minimum_detectable_effect": minimum_detectable_effect,
    "alpha": alpha,
    "power": power,
    "sample_size_per_group": sample_size_per_group,
    "total_sample_size": total_sample_size
}

output_file = (
    output_dir / "experiment_sample_size.csv"
)

with output_file.open("w", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=results.keys()
    )
    writer.writeheader()
    writer.writerow(results)

print(f"\nResults saved at: {output_file}")
print("Sample size calculation completed!")