import csv

from pathlib import Path
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from bisect import bisect_left, bisect_right
from statistics import mean


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    ROOT / "data/processed/mixpanel/events.csv"
)

OUTPUT_DIR = ROOT / "outputs/segmentation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

REFERENCE_DATE = datetime.strptime(
    "20210201", "%Y%m%d"
).date()

customers = {}

# Extract purchase behaviour

with INPUT_FILE.open(
    encoding="utf-8",
    newline=""
) as file:

    reader = csv.DictReader(file)

    for row in reader:

        if row["event_name"] != "purchase":
            continue

        user = row["distinct_id"]

        if not user:
            continue

        purchase_date = datetime.strptime(
            row["event_date"], "%Y%m%d"
        ).date()

        if user not in customers:
            customers[user] = {
                "last_purchase": purchase_date,
                "frequency": 0,
                "monetary": Decimal("0"),
                "missing_revenue": 0
            }

        customer = customers[user]

        customer["frequency"] += 1

        customer["last_purchase"] = max(
            customer["last_purchase"],
            purchase_date
        )

        try:
            revenue = Decimal(row["revenue_usd"])

            if not revenue.is_finite() or revenue < 0:
                raise ValueError("Invalid revenue")

            customer["monetary"] += revenue

        except (InvalidOperation, ValueError):
            customer["missing_revenue"] += 1

# Create RFM customer records

rfm = []
excluded = 0

for customer in customers.values():

    if customer["missing_revenue"] > 0:
        excluded += 1
        continue

    rfm.append({
        "recency": (
            REFERENCE_DATE - customer["last_purchase"]
        ).days,
        "frequency": customer["frequency"],
        "monetary": customer["monetary"]
    })

if not rfm:
    raise ValueError("No valid purchase records found.")

# Quintile-based scoring with consistent scores for ties

def score(value, sorted_values):

    low = bisect_left(sorted_values, value)
    high = bisect_right(sorted_values, value)

    percentile = (
        (low + high) / 2
    ) / len(sorted_values)

    return min(5, int(percentile * 5) + 1)


recency_values = sorted(
    row["recency"] for row in rfm
)

frequency_values = sorted(
    row["frequency"] for row in rfm
)

monetary_values = sorted(
    row["monetary"] for row in rfm
)

# Assign customer segments

segments = defaultdict(list)

for row in rfm:

    row["r_score"] = 6 - score(
        row["recency"], recency_values
    )

    row["f_score"] = score(
        row["frequency"], frequency_values
    )

    row["m_score"] = score(
        row["monetary"], monetary_values
    )

    r = row["recency"]
    f = row["frequency"]
    m = row["m_score"]

    if r <= 30 and f >= 2 and m >= 4:
        segment = "Champions"

    elif r <= 30 and f >= 2:
        segment = "Loyal Customers"

    elif r <= 30 and m >= 4:
        segment = "Recent High Spenders"

    elif r <= 30:
        segment = "Recent One-Time Customers"

    elif f >= 2 or m >= 4:
        segment = "At-Risk Valuable Customers"

    else:
        segment = "Dormant One-Time Customers"

    segments[segment].append(row)

# Generate aggregate segment summary

total_revenue = sum(
    row["monetary"] for row in rfm
)

results = []

for segment, members in segments.items():

    revenue = sum(
        row["monetary"] for row in members
    )

    results.append({
        "customer_segment": segment,
        "customers": len(members),
        "customer_share_pct": round(
            len(members) / len(rfm) * 100, 2
        ),
        "average_recency_days": round(
            mean(row["recency"] for row in members), 2
        ),
        "average_purchase_events": round(
            mean(row["frequency"] for row in members), 2
        ),
        "revenue_usd": float(round(revenue, 2)),
        "revenue_share_pct": round(
            float(revenue / total_revenue * 100), 2
        ) if total_revenue > 0 else 0
    })

results.sort(
    key=lambda row: row["revenue_usd"],
    reverse=True
)

# Validate segment totals

assert sum(
    row["customers"] for row in results
) == len(rfm)

# Save aggregated results

output_file = OUTPUT_DIR / "rfm_segments.csv"

with output_file.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

print("\nGROWTHIQ - RFM CUSTOMER SEGMENTATION")
print("-" * 45)

print(f"Total purchasing users: {len(customers):,}")
print(f"Segmented customers: {len(rfm):,}")
print(f"Excluded incomplete revenue: {excluded}")

print(
    f"Segmented customer revenue: "
    f"${total_revenue:,.2f}"
)

print("\nCUSTOMER SEGMENTS")

for row in results:

    print(
        f"{row['customer_segment']}: "
        f"{row['customers']} customers | "
        f"${row['revenue_usd']:,.2f}"
    )

print(f"\nResults saved at: {output_file}")

print("RFM segmentation completed successfully!")