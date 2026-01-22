from dagster import job, op
import asyncio
import subprocess

# Step 1: Scrape Telegram data
@op
def scrape_telegram_data():
    result = subprocess.run(["python", "src/scraper.py"], capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"Scraper failed: {result.stderr}")

# Step 2: Load raw JSON to PostgreSQL
@op
def load_raw_to_postgres():
    result = subprocess.run(["python", "src/load_raw_to_postgres.py"], capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"Load to Postgres failed: {result.stderr}")

# Step 3: YOLO enrichment
@op
def run_yolo_enrichment():
    result = subprocess.run(["python", "src/yolo_detect.py"], capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"YOLO enrichment failed: {result.stderr}")

# Step 4: (Optional) Run dbt transformations
@op
def run_dbt_transformations():
    result = subprocess.run(["dbt", "run", "--project-dir", "medical_warehouse"], capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"dbt run failed: {result.stderr}")

# Define the DAG
@job
def medical_pipeline():
    scrape_telegram_data()
    load_raw_to_postgres()
    run_yolo_enrichment()
    run_dbt_transformations()
