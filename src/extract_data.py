from pathlib import Path
import csv
from google.cloud import bigquery

# Project folder
BASE_DIR = Path(__file__).resolve().parents[1]

# Input SQL file
sql_path = BASE_DIR / "sql" / "event_frequency.sql"

# Output CSV file
output_path = (
    BASE_DIR / "data" / "processed"
    / "event_frequency_automated.csv"
)

# Read the SQL query
query = sql_path.read_text()

# Connect to BigQuery
client = bigquery.Client(
    project="growthiq-ai-518809",
    location="US"
)

# Limit query processing to 1 GiB
job_config = bigquery.QueryJobConfig(
    maximum_bytes_billed=1024**3
)

# Execute SQL query
results = client.query(
    query,
    job_config=job_config
).result()

# Create output directory if required
output_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

# Save results as CSV
with output_path.open(
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        field.name for field in results.schema
    ])

    for row in results:
        writer.writerow(row.values())

print("Data extracted successfully!")
print("Rows extracted:", results.total_rows)
print("File saved at:", output_path)