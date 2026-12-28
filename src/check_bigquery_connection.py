from google.cloud import bigquery

client = bigquery.Client(
    project="growthiq-ai-518809",
    location="US"
)

query = "SELECT 1 AS connection_test"

job_config = bigquery.QueryJobConfig(
    maximum_bytes_billed=10 * 1024 * 1024
)

results = client.query(
    query,
    job_config=job_config
).result()

for row in results:
    print("Connection test:", row.connection_test)

print("Python connected to BigQuery successfully!")
