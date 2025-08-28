import pandas as pd
import sqlite3
import psycopg2
from sqlalchemy import create_engine
import time

def wait_for_rds_ready():
    """Wait for RDS instance to be available"""
    import boto3
    
    rds = boto3.client('rds')
    print("Waiting for RDS instance to be available...")
    
    while True:
        try:
            response = rds.describe_db_instances(
                DBInstanceIdentifier='streamflix-analytics-db'
            )
            status = response['DBInstances'][0]['DBInstanceStatus']
            endpoint = response['DBInstances'][0].get('Endpoint', {}).get('Address')
            
            if status == 'available' and endpoint:
                print(f"RDS is ready! Endpoint: {endpoint}")
                return endpoint
            else:
                print(f"RDS status: {status}. Waiting...")
                time.sleep(60)
                
        except Exception as e:
            print(f"Checking RDS status: {e}")
            time.sleep(60)

def migrate_data_to_rds():
    """Migrate 3.6M records from SQLite to AWS RDS PostgreSQL"""
    
    # Wait for RDS to be ready
    endpoint = wait_for_rds_ready()
    
    # Connect to RDS PostgreSQL
    pg_engine = create_engine(
        f'postgresql://streamflix_admin:StreamFlix2024!Analytics@{endpoint}/postgres'
    )
    
    # Connect to local SQLite
    sqlite_conn = sqlite3.connect('streamflix.db')
    
    # Tables to migrate
    tables = [
        'users',           # 100K records
        'content',         # 25K records  
        'viewing_events',  # 2.5M records
        'subscriptions',   # 150K records
        'payments',        # 500K records
        'reviews'          # 300K records
    ]
    
    print("Starting data migration to AWS RDS...")
    total_migrated = 0
    
    for table in tables:
        print(f"\nMigrating {table}...")
        
        # Read from SQLite in chunks (for large tables)
        chunk_size = 10000
        offset = 0
        table_count = 0
        
        while True:
            query = f"SELECT * FROM {table} LIMIT {chunk_size} OFFSET {offset}"
            chunk_df = pd.read_sql_query(query, sqlite_conn)
            
            if chunk_df.empty:
                break
                
            # Write to PostgreSQL
            chunk_df.to_sql(
                table, 
                pg_engine, 
                if_exists='append' if offset > 0 else 'replace',
                index=False,
                method='multi'
            )
            
            table_count += len(chunk_df)
            offset += chunk_size
            
            print(f"   Migrated {table_count:,} records...")
            
        total_migrated += table_count
        print(f"   {table} complete: {table_count:,} records")
    
    sqlite_conn.close()
    print(f"\nMigration complete! Total: {total_migrated:,} records")
    print(f"AWS RDS Endpoint: {endpoint}")
    
    return endpoint

if __name__ == "__main__":
    endpoint = migrate_data_to_rds()