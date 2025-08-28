import pandas as pd
import psycopg2
from sqlalchemy import create_engine

def create_tableau_extracts():
    """Create optimized data extracts for Tableau dashboards"""
    
    # Connect to AWS RDS
    engine = create_engine(
        'postgresql://streamflix_admin:StreamFlix2024!Analytics@your-rds-endpoint/postgres'
    )
    
    print("Creating Tableau data extracts...")
    
    # Extract 1: Executive Dashboard Data
    executive_query = """
        SELECT 
            u.user_id,
            u.subscription_tier,
            u.age_group,
            u.region,
            u.engagement_score,
            u.customer_value_segment,
            u.total_watch_hours,
            u.churn_risk_category,
            DATE_TRUNC('month', u.last_updated) as report_month
        FROM user_analytics_summary u
    """
    
    exec_df = pd.read_sql(executive_query, engine)
    exec_df.to_csv('tableau_executive_dashboard.csv', index=False)
    print(f"Executive data: {len(exec_df):,} records")
    
    # Extract 2: Content Performance Data  
    content_query = """
        SELECT 
            c.content_id,
            c.title,
            c.genre,
            c.content_type,
            c.budget_tier,
            c.quality_tier,
            c.total_views,
            c.unique_viewers,
            c.content_performance_score,
            c.performance_category,
            c.avg_completion_rate
        FROM content_performance_summary c
        WHERE c.total_views > 0
    """
    
    content_df = pd.read_sql(content_query, engine)
    content_df.to_csv('tableau_content_performance.csv', index=False)
    print(f"Content data: {len(content_df):,} records")
    
    # Extract 3: Daily Trends Data
    trends_query = """
        SELECT 
            DATE(ve.started_at) as view_date,
            COUNT(DISTINCT ve.user_id) as daily_active_users,
            COUNT(ve.event_id) as total_sessions,
            SUM(ve.watch_duration_minutes) / 60.0 as total_watch_hours,
            AVG(ve.completion_percentage) as avg_completion_rate,
            COUNT(CASE WHEN ve.device_type = 'Smart TV' THEN 1 END) as tv_sessions,
            COUNT(CASE WHEN ve.device_type = 'Mobile' THEN 1 END) as mobile_sessions
        FROM viewing_events ve
        WHERE ve.started_at >= CURRENT_DATE - 90
        GROUP BY DATE(ve.started_at)
        ORDER BY view_date
    """
    
    trends_df = pd.read_sql(trends_query, engine)  
    trends_df.to_csv('tableau_daily_trends.csv', index=False)
    print(f"Trends data: {len(trends_df):,} records")
    
    # Extract 4: Geographic Analysis
    geo_query = """
        SELECT 
            u.region,
            u.subscription_tier,
            COUNT(*) as user_count,
            AVG(u.engagement_score) as avg_engagement,
            SUM(u.total_watch_hours) as total_watch_hours,
            COUNT(CASE WHEN u.customer_value_segment = 'High Value Customer' THEN 1 END) as high_value_users
        FROM user_analytics_summary u
        GROUP BY u.region, u.subscription_tier
    """
    
    geo_df = pd.read_sql(geo_query, engine)
    geo_df.to_csv('tableau_geographic_analysis.csv', index=False)
    print(f"Geographic data: {len(geo_df):,} records")
    
    print("\\nTableau extracts created:")
    print("1. tableau_executive_dashboard.csv - Executive KPIs")
    print("2. tableau_content_performance.csv - Content ROI Analysis") 
    print("3. tableau_daily_trends.csv - Time Series Analysis")
    print("4. tableau_geographic_analysis.csv - Regional Performance")
    
    print("\\nNext steps for Tableau:")
    print("1. Open Tableau Desktop")
    print("2. Connect to these CSV files")
    print("3. Create dashboards using the pre-aggregated data")
    print("4. Publish to Tableau Server/Online")

if __name__ == "__main__":
    create_tableau_extracts()