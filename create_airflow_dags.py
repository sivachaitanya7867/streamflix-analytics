from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator

def create_production_dag():
    """Create production Airflow DAG for StreamFlix Analytics"""
    
    # DAG definition
    dag_content = '''
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
import pandas as pd

default_args = {
    'owner': 'streamflix-analytics-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'email': ['analytics@streamflix.com']
}

dag = DAG(
    'streamflix_daily_analytics',
    default_args=default_args,
    description='StreamFlix Daily Analytics Pipeline - 3.6M Records',
    schedule_interval='0 6 * * *',  # 6 AM daily
    catchup=False,
    tags=['production', 'analytics', 'daily', 'streamflix']
)

def run_data_quality_checks():
    """Comprehensive data quality validation"""
    pg_hook = PostgresHook(postgres_conn_id='streamflix_rds')
    
    # Check 1: Record counts
    tables_expected = {
        'users': 100000,
        'content': 25000, 
        'viewing_events': 2500000,
        'subscriptions': 150000,
        'payments': 500000,
        'reviews': 300000
    }
    
    for table, expected in tables_expected.items():
        count = pg_hook.get_first(f"SELECT COUNT(*) FROM {table}")[0]
        if count < expected * 0.9:  # Allow 10% variance
            raise ValueError(f"{table} has {count} records, expected ~{expected}")
        print(f"✓ {table}: {count:,} records")
    
    # Check 2: Data freshness
    latest_event = pg_hook.get_first(
        "SELECT MAX(started_at) FROM viewing_events"
    )[0]
    
    if latest_event < datetime.now() - timedelta(days=7):
        raise ValueError("Viewing events are stale")
    
    print("✓ All data quality checks passed")

def calculate_daily_kpis():
    """Calculate executive KPIs"""
    pg_hook = PostgresHook(postgres_conn_id='streamflix_rds')
    
    # Daily active users
    dau_query = """
        INSERT INTO daily_kpis (metric_date, metric_name, metric_value)
        SELECT 
            CURRENT_DATE - 1 as metric_date,
            'daily_active_users' as metric_name,
            COUNT(DISTINCT user_id) as metric_value
        FROM viewing_events 
        WHERE DATE(started_at) = CURRENT_DATE - 1
    """
    
    # Total watch hours
    hours_query = """
        INSERT INTO daily_kpis (metric_date, metric_name, metric_value)
        SELECT 
            CURRENT_DATE - 1,
            'total_watch_hours',
            SUM(watch_duration_minutes) / 60.0
        FROM viewing_events 
        WHERE DATE(started_at) = CURRENT_DATE - 1
    """
    
    # High value customers
    hvc_query = """
        INSERT INTO daily_kpis (metric_date, metric_name, metric_value)
        SELECT 
            CURRENT_DATE - 1,
            'high_value_customers',
            COUNT(*)
        FROM user_analytics_summary 
        WHERE customer_value_segment = 'High Value Customer'
    """
    
    for query in [dau_query, hours_query, hvc_query]:
        pg_hook.run(query)
    
    print("✓ Daily KPIs calculated")

def send_executive_report():
    """Generate and send executive summary"""
    pg_hook = PostgresHook(postgres_conn_id='streamflix_rds')
    
    # Get latest KPIs
    kpis = pg_hook.get_records("""
        SELECT metric_name, metric_value 
        FROM daily_kpis 
        WHERE metric_date = CURRENT_DATE - 1
    """)
    
    report = "StreamFlix Daily Analytics Report\\n"
    report += "=" * 40 + "\\n"
    
    for metric_name, value in kpis:
        report += f"{metric_name.replace('_', ' ').title()}: {value:,.0f}\\n"
    
    print(report)
    # In production: send email/Slack notification

# Task definitions
data_quality_task = PythonOperator(
    task_id='data_quality_validation',
    python_callable=run_data_quality_checks,
    dag=dag
)

dbt_run_task = BashOperator(
    task_id='run_dbt_models',
    bash_command='cd /opt/airflow/dags/dbt && dbt run --target prod',
    dag=dag
)

dbt_test_task = BashOperator(
    task_id='test_dbt_models', 
    bash_command='cd /opt/airflow/dags/dbt && dbt test --target prod',
    dag=dag
)

kpi_calculation_task = PythonOperator(
    task_id='calculate_daily_kpis',
    python_callable=calculate_daily_kpis,
    dag=dag
)

executive_report_task = PythonOperator(
    task_id='send_executive_report',
    python_callable=send_executive_report,
    dag=dag
)

# Task dependencies
data_quality_task >> dbt_run_task >> dbt_test_task >> kpi_calculation_task >> executive_report_task
'''
    
    # Save DAG file
    with open('streamflix_daily_analytics.py', 'w') as f:
        f.write(dag_content)
    
    print("Production Airflow DAG created: streamflix_daily_analytics.py")
    print("This DAG will:")
    print("- Validate 3.6M records daily")
    print("- Run dbt transformations") 
    print("- Calculate executive KPIs")
    print("- Generate automated reports")

if __name__ == "__main__":
    create_production_dag()