{{ config(materialized='view') }}

WITH user_viewing_stats AS (
    SELECT 
        u.user_id,
        u.subscription_tier,
        u.age_group,
        u.region,
        
        -- Viewing behavior aggregations
        COUNT(ve.event_id) as total_viewing_sessions,
        SUM(ve.watch_duration_minutes) as total_watch_time_minutes,
        AVG(ve.watch_duration_minutes) as avg_session_duration,
        AVG(ve.completion_percentage) as avg_completion_rate,
        AVG(ve.engagement_score) as avg_engagement_score,
        
        -- Content diversity
        COUNT(DISTINCT ve.content_id) as unique_content_watched,
        COUNT(DISTINCT ve.session_date) as active_days,
        
        -- Device preferences
        COUNT(CASE WHEN ve.device_type = 'Smart TV' THEN 1 END) as tv_sessions,
        COUNT(CASE WHEN ve.device_type = 'Mobile' THEN 1 END) as mobile_sessions,
        
        -- Time preferences
        COUNT(CASE WHEN ve.viewing_time_block = 'Prime Time (6-10 PM)' THEN 1 END) as prime_time_sessions
        
    FROM {{ ref('stg_users') }} u
    LEFT JOIN {{ ref('stg_viewing_events') }} ve ON u.user_id = ve.user_id
    GROUP BY u.user_id, u.subscription_tier, u.age_group, u.region
)

SELECT *,
    -- SQLite-compatible engagement score calculation
    CASE 
        WHEN ((total_viewing_sessions * 0.3) + 
              (CASE WHEN active_days > 30 THEN 30 ELSE active_days END * 1.5) + 
              (avg_completion_rate * 0.4) +
              (unique_content_watched * 0.8)) > 100 
        THEN 100
        ELSE ((total_viewing_sessions * 0.3) + 
              (CASE WHEN active_days > 30 THEN 30 ELSE active_days END * 1.5) + 
              (avg_completion_rate * 0.4) +
              (unique_content_watched * 0.8))
    END as overall_engagement_score,
    
    -- Churn risk assessment
    CASE 
        WHEN active_days = 0 THEN 'High Risk'
        WHEN active_days <= 7 THEN 'Medium Risk'  
        ELSE 'Low Risk'
    END as churn_risk_category

FROM user_viewing_stats