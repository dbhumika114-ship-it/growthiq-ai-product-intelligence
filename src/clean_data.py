from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
data_dir = BASE_DIR / "data" / "processed"

# Load extracted data
df = pd.read_csv(
    data_dir / "event_frequency_automated.csv"
)

# Standardise column names
df.columns = df.columns.str.strip().str.lower()

# Standardise event names
df["event_name"] = (
    df["event_name"].astype("string").str.strip()
)

# Convert event counts into numeric values
df["total_events"] = pd.to_numeric(
    df["total_events"], errors="raise"
)

# Validate missing values and duplicates
if df[["event_name", "total_events"]].isna().any().any():
    raise ValueError("Missing values detected")

if df["event_name"].eq("").any():
    raise ValueError("Empty event name detected")

if df["event_name"].duplicated().any():
    raise ValueError("Duplicate event names detected")

if (
    (df["total_events"] < 0).any()
    or (df["total_events"] % 1 != 0).any()
):
    raise ValueError("Invalid event counts detected")

# Calculate total events
total = df["total_events"].sum()

if total <= 0:
    raise ValueError("Total events must be positive")

# Calculate event contribution
df["event_share_pct"] = (
    df["total_events"] / total * 100
).round(2)

# Rank events
df["event_rank"] = (
    df["total_events"]
    .rank(method="dense", ascending=False)
    .astype(int)
)

# Sort results
df = df.sort_values("event_rank")

# Save cleaned dataset
df.to_csv(
    data_dir / "event_frequency_clean.csv",
    index=False
)

print(df.to_string(index=False))
print("\nTotal events:", total)
print("Data transformation completed successfully!")