import csv

from collections import defaultdict, Counter
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    ROOT / "data/processed/mixpanel/events.csv"
)

OUTPUT_DIR = ROOT / "outputs/engagement"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

START_DATE = datetime.strptime(
    "20201101", "%Y%m%d"
).date()

END_DATE = datetime.strptime(
    "20210131", "%Y%m%d"
).date()

daily_users = defaultdict(set)
daily_events = Counter()

feature_users = defaultdict(set)
feature_events = Counter()

all_users = set()
total_events = 0

# Read event-level sample

with INPUT_FILE.open(
    encoding="utf-8",
    newline=""
) as file:

    reader = csv.DictReader(file)

    for row in reader:

        user = row["distinct_id"]
        event_name = row["event_name"]

        event_date = datetime.strptime(
            row["event_date"], "%Y%m%d"
        ).date()

        if not user:
            continue

        if not START_DATE <= event_date <= END_DATE:
            continue

        daily_users[event_date].add(user)
        daily_events[event_date] += 1

        feature_users[event_name].add(user)
        feature_events[event_name] += 1

        all_users.add(user)
        total_events += 1


if not all_users:
    raise ValueError("No valid users found.")

# Calculate daily engagement metrics

results = []
seen_users = set()

current_date = START_DATE

while current_date <= END_DATE:

    users_today = daily_users[current_date]

    dau = len(users_today)

    elapsed_days = (
        current_date - START_DATE
    ).days + 1

    wau = None
    mau = None

    if elapsed_days >= 7:

        weekly_users = set().union(
            *[
                daily_users[
                    current_date - timedelta(days=i)
                ]
                for i in range(7)
            ]
        )

        wau = len(weekly_users)

    if elapsed_days >= 30:

        monthly_users = set().union(
            *[
                daily_users[
                    current_date - timedelta(days=i)
                ]
                for i in range(30)
            ]
        )

        mau = len(monthly_users)

    stickiness = (
        round(dau / mau * 100, 2)
        if mau else None
    )

    first_observed_users = len(
        users_today - seen_users
    )

    returning_users = len(
        users_today & seen_users
    )

    results.append({
        "date": current_date.isoformat(),
        "dau": dau,
        "wau_rolling_7d": wau,
        "mau_rolling_30d": mau,
        "stickiness_pct": stickiness,
        "first_observed_users": first_observed_users,
        "returning_users": returning_users,
        "total_events": daily_events[current_date],
        "events_per_user": round(
            daily_events[current_date] / dau, 2
        ) if dau else 0
    })

    seen_users.update(users_today)

    current_date += timedelta(days=1)

# Save daily engagement metrics

daily_output = OUTPUT_DIR / "daily_engagement.csv"

with daily_output.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

# Calculate feature usage proxies

feature_results = []

for event_name, users in feature_users.items():

    feature_results.append({
        "event_name": event_name,
        "unique_users": len(users),
        "total_events": feature_events[event_name],
        "user_adoption_pct": round(
            len(users) / len(all_users) * 100, 2
        ),
        "events_per_feature_user": round(
            feature_events[event_name] / len(users), 2
        )
    })

feature_results.sort(
    key=lambda x: x["unique_users"],
    reverse=True
)

feature_output = OUTPUT_DIR / "feature_usage.csv"

with feature_output.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=feature_results[0].keys()
    )

    writer.writeheader()
    writer.writerows(feature_results)

# Print summary

average_dau = mean(
    row["dau"] for row in results
)

valid_stickiness = [
    row["stickiness_pct"]
    for row in results
    if row["stickiness_pct"] is not None
]

print("\nGROWTHIQ - USER ENGAGEMENT ANALYSIS")
print("-" * 45)
print("Data source: Historical user-level sample")

print(f"Total events: {total_events:,}")
print(f"Unique sampled users: {len(all_users):,}")
print(f"Days analysed: {len(results)}")

print(f"Average DAU: {average_dau:,.2f}")

if valid_stickiness:
    print(
        f"Average stickiness: "
        f"{mean(valid_stickiness):.2f}%"
    )

print("\nTOP 5 FEATURE USAGE METRICS")

for feature in feature_results[:5]:

    print(
        f"{feature['event_name']}: "
        f"{feature['user_adoption_pct']}%"
    )

missing_days = sum(
    row["total_events"] == 0
    for row in results
)

print(f"\nDays with no sampled events: {missing_days}")
print(f"Daily metrics saved: {daily_output}")
print(f"Feature usage saved: {feature_output}")

print("\nEngagement analysis completed successfully!")