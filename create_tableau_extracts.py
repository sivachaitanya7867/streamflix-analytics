import psycopg2
import pandas as pd

def demonstrate_cloud_platform():
    print("StreamFlix Analytics - Cloud Platform Demonstration")
    print("="*60)
    
    conn = psycopg2.connect(
        host="streamflix-analytics-db.cw9cwoku2hq3.us-east-1.rds.amazonaws.com",
        database="postgres",
        user="streamflix_admin", 
        password="StreamFlix2024!Analytics"
    )
    
    # Executive KPIs
    query = """
        SELECT 
            COUNT(*) as total_users,
            COUNT(CASE WHEN customer_value_segment = 'High Value Customer' THEN 1 END) as high_value_customers,
            ROUND(AVG(engagement_score), 2) as avg_engagement,
            ROUND(SUM(total_watch_hours), 0) as platform_hours
        FROM analytics.user_analytics_summary
    """
    
    df = pd.read_sql(query, conn)
    result = df.iloc[0]
    
    print("EXECUTIVE DASHBOARD METRICS:")
    print(f"Total Users: {result['total_users']:,}")
    print(f"High Value Customers: {result['high_value_customers']:,}")
    print(f"Average Engagement Score: {result['avg_engagement']}")
    print(f"Total Platform Hours: {result['platform_hours']:,}")
    
    # Content Performance  
    content_query = """
        SELECT title, genre, total_views, content_performance_score
        FROM analytics.content_performance_summary
        ORDER BY content_performance_score DESC LIMIT 5
    """
    
    content_df = pd.read_sql(content_query, conn)
    print("\nTOP PERFORMING CONTENT:")
    for _, row in content_df.iterrows():
        print(f"- {row['title']}: {row['total_views']:,} views, {row['content_performance_score']:.1f} score")
    
    conn.close()
    print("\nCloud analytics platform operational on AWS infrastructure")

if __name__ == "__main__":
    demonstrate_cloud_platform()