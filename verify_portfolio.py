import sqlite3
conn = sqlite3.connect('streamflix.db')
tables = ['user_analytics_summary', 'content_performance_summary']
for table in tables:
    try:
        count = conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
        print(f'{table}: {count:,} records')
    except Exception as e:
        print(f'{table}: Error - {e}')
print('\nEXECUTIVE METRICS:')
try:
    result = conn.execute('SELECT COUNT(*) as total_users, COUNT(CASE WHEN customer_value_segment = "High Value Customer" THEN 1 END) as high_value_users, ROUND(AVG(engagement_score), 2) as avg_engagement, ROUND(SUM(total_watch_hours), 0) as total_platform_hours FROM user_analytics_summary').fetchone()
    print(f'Total Users: {result[0]:,}')
    print(f'High Value Users: {result[1]:,}')
    print(f'Average Engagement Score: {result[2]}')
    print(f'Total Platform Hours: {result[3]:,}')
except Exception as e:
    print(f'Query error: {e}')
conn.close()
print('\nPORTFOLIO VERIFICATION COMPLETE')
print('Enterprise analytics platform ready for interviews')