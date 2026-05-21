import pandas as pd
import requests
import sqlite3
import logging
from pathlib import Path

# ----------------------------
# Setup folders
# ----------------------------
Path("data").mkdir(exist_ok=True)
Path("database").mkdir(exist_ok=True)
Path("logs").mkdir(exist_ok=True)

# ----------------------------
# Logging setup
# ----------------------------
logging.basicConfig(
    filename="logs/etl.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

API_URL = "https://jsonplaceholder.typicode.com/posts"
DB_PATH = "database/etl.db"

# ----------------------------
# EXTRACT
# ----------------------------
def extract():
    try:
        logging.info("Starting data extraction...")

        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()

        data = response.json()

        df = pd.DataFrame(data)

        # Save raw data
        df.to_csv("data/raw_data.csv", index=False)

        logging.info(f"Extracted {len(df)} rows.")

        return df

    except requests.exceptions.RequestException as e:
        logging.error(f"API Error: {e}")
        return pd.DataFrame()

# ----------------------------
# TRANSFORM
# ----------------------------
def transform(df):
    try:
        logging.info("Starting transformation...")

        if df.empty:
            logging.warning("Empty dataframe received.")
            return df

        # Remove duplicates
        df = df.drop_duplicates()

        # Handle null values
        df = df.fillna("Unknown")

        # Fix data types
        df["userId"] = df["userId"].astype(int)
        df["id"] = df["id"].astype(int)

        # Add calculated columns
        df["title_length"] = df["title"].apply(len)
        df["body_length"] = df["body"].apply(len)

        logging.info("Transformation completed.")

        return df

    except Exception as e:
        logging.error(f"Transform Error: {e}")
        return pd.DataFrame()

# ----------------------------
# LOAD
# ----------------------------
def load(df):
    try:
        logging.info("Starting load process...")

        if df.empty:
            logging.warning("No data to load.")
            return

        conn = sqlite3.connect(DB_PATH)

        # Bonus: prevent duplicates
        existing_ids = pd.read_sql(
            "SELECT id FROM posts",
            conn
        ) if table_exists(conn, "posts") else pd.DataFrame()

        if not existing_ids.empty:
            df = df[~df["id"].isin(existing_ids["id"])]

        # Load into SQLite
        df.to_sql(
            "posts",
            conn,
            if_exists="append",
            index=False
        )

        # Export clean CSV
        df.to_csv("data/clean_data.csv", index=False)

        conn.close()

        logging.info(f"Loaded {len(df)} new rows.")

    except Exception as e:
        logging.error(f"Load Error: {e}")

# ----------------------------
# Check if table exists
# ----------------------------
def table_exists(conn, table_name):
    query = f"""
    SELECT name
    FROM sqlite_master
    WHERE type='table'
    AND name='{table_name}';
    """

    result = conn.execute(query).fetchall()

    return len(result) > 0

# ----------------------------
# MAIN PIPELINE
# ----------------------------
def run_pipeline():
    logging.info("ETL Pipeline Started")

    df = extract()

    transformed_df = transform(df)

    load(transformed_df)

    logging.info("ETL Pipeline Finished")

# ----------------------------
# Run
# ----------------------------
if __name__ == "__main__":
    run_pipeline()