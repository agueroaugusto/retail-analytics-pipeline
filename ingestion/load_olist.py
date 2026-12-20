from pathlib import Path
import duckdb

RAW_DIR = Path("data/raw/olist")
DB_PATH = Path("data/warehouse.duckdb")

DB_PATH.parent.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(DB_PATH))
con.execute("CREATE SCHEMA IF NOT EXISTS raw;")

csv_files = sorted(RAW_DIR.glob("*.csv"))
if not csv_files:
    raise FileNotFoundError(f"No CSV files found in {RAW_DIR}")

for csv_path in csv_files:
    table_name = (
        csv_path.stem.removeprefix("olist_")
        .removesuffix("_dataset")
        .replace("-", "_")
    )
    con.execute(
        f"""
        CREATE OR REPLACE TABLE raw.{table_name} AS
        SELECT * FROM read_csv_auto('{csv_path.as_posix()}', header=True);
        """
    )
    count = con.execute(f"SELECT COUNT(*) FROM raw.{table_name}").fetchone()[0]
    print(f"Loaded raw.{table_name}: {count:,} rows")

con.close()
