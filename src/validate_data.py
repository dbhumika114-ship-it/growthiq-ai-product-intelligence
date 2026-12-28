from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

data_dir = BASE_DIR / "data" / "processed"

# Load both datasets
manual = pd.read_csv(
    data_dir / "event_frequency.csv"
)

automated = pd.read_csv(
    data_dir / "event_frequency_automated.csv"
)

# Standardise column names
manual = manual.rename(
    columns={"event_count": "total_events"}
)

automated = automated.rename(
    columns={"event_count": "total_events"}
)

# Compare event-level counts
comparison = manual.merge(
    automated,
    on="event_name",
    how="outer",
    suffixes=("_manual", "_automated"),
    validate="one_to_one",
    indicator=True
)

comparison["difference"] = (
    comparison["total_events_manual"]
    - comparison["total_events_automated"]
)

comparison["match"] = (
    comparison["_merge"].eq("both")
    & comparison["difference"].eq(0)
)

# Display results
print(comparison.to_string(index=False))

print("\n--- Validation Summary ---")

print("Manual rows:", len(manual))
print("Automated rows:", len(automated))
print("Matching rows:", comparison["match"].sum())
print("Mismatched rows:", (~comparison["match"]).sum())

if comparison["match"].all():
    print("Validation PASSED!")
else:
    print("Validation FAILED. Investigate differences.")

# Save validation report
comparison.to_csv(
    data_dir / "event_frequency_validation.csv",
    index=False
)