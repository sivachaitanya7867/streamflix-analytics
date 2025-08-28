{{ config(materialized='table') }}

WITH daily_metrics AS (
    SELECT 
        ve.session_start_timestamp::DATE as metric_date,
        COUNT(DISTINCT ve.user_id) as daily_active_users,
        COUNT(ve.event_id) as daily_sessions,
        SUM(ve.watch_duration_minutes) as daily_watch_minutes,
        AVG(ve.completion_percentage) as avg_completion_rate,
        COUNT(DISTINCT ve.content_id) as unique_content_consumed
        
    FROM {{ ref('stg_viewing_events') }} ve
    GROUP BY ve.session_start_timestamp::DATE
),

subscription_metrics AS (
    SELECT 
        subscription_tier,
        COUNT(*) as user_count,
        AVG(engagement_score) as avg_engagement_score
    FROM {{ ref('user_analytics_summary') }}
    GROUP BY subscription_tier
),

content_metrics AS (
    SELECT 
        genre,
        COUNT(*) as content_count,
        AVG(content_performance_score) as avg_performance_score
    FROM {{ ref('content_performance_summary') }}
    GROUP BY genre
),

kpi_summary AS (
    SELECT 
        'Total Users' as metric_name,
        COUNT(*) as metric_value,
        'users' as metric_unit
    FROM {{ ref('user_analytics_summary') }}
    
    UNION ALL
    
    SELECT 
        'Total Content',
        COUNT(*),
        'titles'
    FROM {{ ref('content_performance_summary') }}
    
    UNION ALL
    
    SELECT 
        'Total Watch Hours',
        ROUND(SUM(total_watch_hours), 0),
        'hours'
    FROM {{ ref('user_analytics_summary') }}
    
    UNION ALL
    
    SELECT 
        'High Value Customers',
        COUNT(*),
        'users'
    FROM {{ ref('user_analytics_summary') }}
    WHERE customer_value_segment = 'High Value Customer'
)

SELECT 
    'KPIs' as dashboard_section,
    metric_name,
    metric_value,
    metric_unit,
    CURRENT_TIMESTAMP as last_updated
FROM kpi_summary

UNION ALL

SELECT 
    'Daily Trends' as dashboard_section,
    'Active Users on ' || metric_date::text,
    daily_active_users,
    'users',
    CURRENT_TIMESTAMP
FROM daily_metrics
WHERE metric_date >= CURRENT_DATE - INTERVAL '7 days'