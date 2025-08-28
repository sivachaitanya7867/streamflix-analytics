import sqlite3
import pandas as pd
import os

print("StreamFlix SQLite Data Loader")
print("Loading 3.575 million records into SQLite...")

# Path to your CSV files
csv_path = r"C:\Users\91918\streamfix-analytics\database"

# Connect to SQLite database
conn = sqlite3.connect('streamflix.db')

# Load data from CSV files
tables = ['users', 'content', 'viewing_events', 'subscriptions', 'payments', 'reviews']
total_records = 0

for table in tables:
    csv_file = os.path.join(csv_path, f'{table}.csv')
    if os.path.exists(csv_file):
        print(f"Loading {table}...")
        df = pd.read_csv(csv_file)
        df.to_sql(table, conn, if_exists='replace', index=False)
        print(f"Loaded {len(df):,} records")
        total_records += len(df)
    else:
        print(f"Warning: {csv_file} not found")

conn.close()
print(f"Total records loaded: {total_records:,}")
print("SQLite database ready!")