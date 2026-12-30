import csv

from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    ROOT / "data/processed/mixpanel/events.csv"
)

OUTPUT_DIR = ROOT / "outputs/insights"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sessions = {}

# Identify eligible product-view and cart events

with INPUT_FILE.open(
    encoding="utf-8",
    newline=""
) as file:

    for row in csv.DictReader(file):

        event = row["event_name"]

        if event not in ["view_item", "add_to_cart"]:
            continue

        user = row["distinct_id"]
        session_id = row["session_id"]

        if not user or not session_id:
            continue

        key = (user, session_id)

        timestamp = int(row["event_timestamp"])

        if key not in sessions:
            sessions[key] = {
                "first_view": None,
                "latest_cart": None
            }

        session = sessions[key]

        if event == "view_item":

            view = (
                timestamp,
                row["device"] or "Unknown",
                row["traffic_source"] or "Unknown",
                row["traffic_medium"] or "Unknown"
            )

            if (
                session["first_view"] is None
                or view < session["first_view"]
            ):
                session["first_view"] = view

        elif event == "add_to_cart":

            previous = session["latest_cart"]

            if previous is None or timestamp > previous:
                session["latest_cart"] = timestamp

# Aggregate sessions by device and acquisition source

groups = defaultdict(
    lambda: {
        "eligible_sessions": 0,
        "converted_sessions": 0
    }
)

for session in sessions.values():

    view = session["first_view"]
    cart = session["latest_cart"]

    if view is None:
        continue

    view_time, device, source, medium = view

    converted = (
        cart is not None and cart > view_time
    )

    dimensions = [
        ("Overall", "All Sessions"),
        ("Device", device),
        ("Acquisition", f"{source} / {medium}")
    ]

    for dimension, segment in dimensions:

        group = groups[(dimension, segment)]

        group["eligible_sessions"] += 1
        group["converted_sessions"] += int(converted)

# Establish overall conversion benchmark

overall = groups[("Overall", "All Sessions")]

total_sessions = overall["eligible_sessions"]

total_converted = overall["converted_sessions"]

if total_sessions == 0:
    raise ValueError("No eligible product-view sessions.")

total_dropped = total_sessions - total_converted

baseline = total_converted / total_sessions

# Calculate diagnostic metrics

results = []

for (dimension, segment), group in groups.items():

    eligible = group["eligible_sessions"]

    converted = group["converted_sessions"]

    dropped = eligible - converted

    conversion = converted / eligible

    results.append({
        "dimension": dimension,
        "segment": segment,
        "eligible_sessions": eligible,
        "converted_sessions": converted,
        "dropped_sessions": dropped,
        "conversion_rate_pct": round(
            conversion * 100, 2
        ),
        "drop_off_rate_pct": round(
            (1 - conversion) * 100, 2
        ),
        "conversion_gap_pp": round(
            (conversion - baseline) * 100, 2
        ),
        "drop_off_share_pct": round(
            dropped / total_dropped * 100, 2
        ) if total_dropped else 0,
        "minimum_volume_met": eligible >= 100
    })

# Validate dimension totals

for dimension in ["Device", "Acquisition"]:

    subset = [
        row for row in results
        if row["dimension"] == dimension
    ]

    assert sum(
        row["eligible_sessions"] for row in subset
    ) == total_sessions

    assert sum(
        row["converted_sessions"] for row in subset
    ) == total_converted

# Sort results

results.sort(
    key=lambda row: (
        row["dimension"],
        -row["dropped_sessions"]
    )
)

output_file = OUTPUT_DIR / "funnel_diagnostics.csv"

with output_file.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

print("\nGROWTHIQ - ROOT CAUSE ANALYSIS")
print("-" * 45)

print(f"Eligible sessions: {total_sessions:,}")
print(f"Converted sessions: {total_converted:,}")
print(f"Dropped sessions: {total_dropped:,}")
print(f"Overall conversion: {baseline:.2%}")

print("\nSEGMENT PERFORMANCE")

for row in results:

    if row["minimum_volume_met"]:

        print(
            f"{row['dimension']} | "
            f"{row['segment']} | "
            f"Conversion: {row['conversion_rate_pct']}% | "
            f"Dropped: {row['dropped_sessions']} | "
            f"Gap: {row['conversion_gap_pp']} pp"
        )

print(f"\nResults saved at: {output_file}")

print("Root cause diagnostic analysis completed!")