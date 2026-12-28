from pathlib import Path
from google.cloud import bigquery

BASE_DIR = Path(__file__).resolve().parents[1]
sql_dir = BASE_DIR / "sql"

client = bigquery.Client(
    project="growthiq-ai-518809",
    location="US"
)

total_bytes = 0

for sql_file in sorted(sql_dir.glob("*.sql")):

    query = sql_file.read_text()

    job_config = bigquery.QueryJobConfig(
        dry_run=True,
        use_query_cache=False
    )

    try:
        job = client.query(
            query,
            job_config=job_config
        )

        bytes_processed = job.total_bytes_processed or 0

        size_mb = bytes_processed / (1024 ** 2)

        total_bytes += bytes_processed

        print(f"{sql_file.name}: {size_mb:.2f} MiB")

    except Exception as error:
        print(f"{sql_file.name}: ERROR - {error}")

print("\nTotal estimated data processing:")
print(f"{total_bytes / (1024 ** 3):.2f} GiB")