from pathlib import Path
import csv
from google.cloud import bigquery

BASE_DIR = Path(__file__).resolve().parents[1]

sql_dir = BASE_DIR / "sql"
output_dir = BASE_DIR / "data" / "processed" / "automated"

output_dir.mkdir(parents=True, exist_ok=True)

client = bigquery.Client(
    project="growthiq-ai-518809",
    location="US"
)

# Processing safeguards
GIB = 1024 ** 3
per_query_limit = 2 * GIB
total_limit = 12 * GIB

total_billed = 0

for sql_file in sorted(sql_dir.glob("*.sql")):

    output_path = output_dir / f"{sql_file.stem}.csv"

    # Avoid repeated extraction
    if output_path.exists():
        print(f"Skipping: {sql_file.name}")
        continue

    remaining = total_limit - total_billed

    if remaining <= 0:
        print("Batch billing limit reached.")
        break

    query_limit = min(per_query_limit, remaining)

    job_config = bigquery.QueryJobConfig(
        maximum_bytes_billed=query_limit
    )

    query = sql_file.read_text()

    print(f"Executing: {sql_file.name}")

    job = client.query(
        query,
        job_config=job_config
    )

    results = job.result()

    billed = job.total_bytes_billed
    total_billed += billed if billed is not None else query_limit

    temporary_path = output_path.with_suffix(".tmp")

    with temporary_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            field.name for field in results.schema
        ])

        for row in results:
            writer.writerow(row.values())

    temporary_path.replace(output_path)

    print(f"Saved: {output_path.name}")
    print(f"Rows: {results.total_rows}")

print("\nBatch extraction finished.")
print(f"Tracked billed data: {total_billed / GIB:.2f} GiB")