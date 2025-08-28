import pandas as pd
from sqlalchemy import create_engine

# Your actual RDS endpoint
RDS_ENDPOINT = "streamflix-analytics-db.cw9cwoku2hq3.us-east-1.rds.amazonaws.com"

engine = create_engine(f'postgresql://streamflix_admin:StreamFlix2024!Analytics@{RDS_ENDPOINT}/postgres')

print("Creating Tableau dashboard extracts from AWS RDS...")

# Executive KPI Extract
exec_query = """
    SELECT 
        subscription_tier,
        age_group,
        region,
        customer_value_segment,
        churn_risk_category,
        COUNT(*) as user_count,
        AVG(engagement_score) as avg_engagement,
        SUM(total_watch_hours) as total_hours
    FROM analytics.user_analytics_summary
    GROUP BY subscription_tier, age_group, region, customer_value_segment, churn_risk_category
"""

exec_df = pd.read_sql(exec_query, engine)
exec_df.to_csv('tableau_executive_kpis.csv', index=False)
print(f"Executive KPIs: {len(exec_df)} records")

# Content Performance Extract
content_query = """
    SELECT 
        title,
        genre,
        content_type,
        budget_tier,
        total_views,
        unique_viewers,
        avg_completion_rate,
        content_performance_score,
        performance_category
    FROM analytics.content_performance_summary
    WHERE total_views > 0
    ORDER BY content_performance_score DESC
    LIMIT 1000
"""

content_df = pd.read_sql(content_query, engine)
content_df.to_csv('tableau_content_performance.csv', index=False)
print(f"Content Performance: {len(content_df)} records")

print("Tableau extracts ready for dashboard creation")