from pathlib import Path
import getpass
import re
import pandas as pd

from sqlalchemy import create_engine, text, URL
from sqlalchemy.types import Date, Numeric
from decimal import Decimal

BASE_DIR = Path(__file__).resolve().parents[1]

data_dir = (
    BASE_DIR / "data" / "processed" / "automated"
)

# PostgreSQL connection
url = URL.create(
    "postgresql+psycopg",
    username=getpass.getuser(),
    database="growthiq",
    query={"host": "/tmp", "port": "5432"}
)

engine = create_engine(url)

# Find automated CSV datasets
csv_files = sorted(data_dir.glob("*.csv"))

if len(csv_files) != 11:
    raise ValueError("Expected 11 automated CSV files")

# Load datasets inside a transaction
with engine.begin() as connection:

    for csv_file in csv_files:

        table_name = csv_file.stem

        if not re.fullmatch(r"[a-z][a-z0-9_]*", table_name):
            raise ValueError("Invalid table name")

        headers = pd.read_csv(csv_file, nrows=0).columns

        string_columns = {
            col: "string"
            for col in ["product_id", "revenue_usd"]
            if col in headers
        }

        df = pd.read_csv(
            csv_file,
            dtype=string_columns
        )

        sql_types = {}

        # Preserve date and revenue types
        for col in ["date", "cohort_month"]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col]).dt.date
                sql_types[col] = Date()

        if "revenue_usd" in df.columns:
            df["revenue_usd"] = df["revenue_usd"].map(
                lambda x: Decimal(str(x))
                if pd.notna(x) else None
            )
            sql_types["revenue_usd"] = Numeric(20, 2)

        # Create and populate the table
        df.to_sql(
            name=table_name,
            con=connection,
            schema="staging",
            if_exists="fail",
            index=False,
            dtype=sql_types
        )

        # Validate database row count
        row_count = connection.execute(
            text(
                f'SELECT COUNT(*) '
                f'FROM staging."{table_name}"'
            )
        ).scalar_one()

        if row_count != len(df):
            raise ValueError(
                f"Row count mismatch: {table_name}"
            )

        print(f"Loaded: {table_name}")
        print(f"Validated rows: {row_count}")

engine.dispose()

print("\nAll datasets loaded successfully!")