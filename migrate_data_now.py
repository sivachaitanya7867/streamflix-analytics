import boto3
import pandas as pd
import sqlite3
from sqlalchemy import create_engine
import time

def get_rds_endpoint():
    rds = boto3.client('rds')
    response = rds.describe_db_instances(DBInstanceIdentifier='streamflix-analytics-db')
    status = response['DBInstances'][0]['DBInstanceStatus']
    
    if status != 'available':
        print(f"RDS status: {status}. Please wait...")
        return None
    
    endpoint = response['DBInstances'][0]['Endpoint']['Address']
    print(f"RDS ready! Endpoint: {endpoint}")
    return endpoint

def migrate_to_rds():
    endpoint = get_rds_endpoint()
    if not endpoint:
        return
    
    # Connect to AWS RDS
    pg_engine = create_engine(f'postgresql://streamflix_admin:StreamFlix2024!Analytics@{endpoint}/postgres')
    
    # Connect to local SQLite
    sqlite_conn = sqlite3.connect('streamflix.db')
    
    tables = ['users', 'content', 'viewing_events', 'subscriptions', 'payments', 'reviews']
    
    for table in tables:
        print(f"Migrating {table}...")
        df = pd.read_sql_query(f"SELECT * FROM {table}", sqlite_conn)
        df.to_sql(table, pg_engine, if_exists='replace', index=False, chunksize=1000)
        print(f"  {len(df):,} records migrated")
    
    sqlite_conn.close()
    print(f"\nMigration complete to: {endpoint}")

if __name__ == "__main__":
    migrate_to_rds()