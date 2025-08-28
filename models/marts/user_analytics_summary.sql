{{ config(materialized='table') }}

WITH engagement_data AS (
    SELECT * FROM {{ ref('int_user_engagement') }}
),

final_summary AS (
    SELECT 
        user_id,
        subscription_tier,
        age_group,
        region,
        
        -- Core metrics
        total_viewing_sessions,
        total_watch_time_minutes,
        ROUND(total_watch_time_minutes / 60.0, 2) as total_watch_hours,
        unique_content_watched,
        active_days,
        
        -- Advanced analytics
        ROUND(avg_session_duration, 2) as avg_session_duration_minutes,
        ROUND(avg_completion_rate, 2) as avg_completion_rate_percent,
        
        -- SQLite-compatible engagement score calculation
        CASE 
            WHEN ((total_viewing_sessions * 0.3) + 
                  (CASE WHEN active_days > 30 THEN 30 ELSE active_days END * 1.5) + 
                  (avg_completion_rate * 0.4) +
                  (unique_content_watched * 0.8)) > 100 
            THEN 100
            ELSE ROUND(((total_viewing_sessions * 0.3) + 
                       (CASE WHEN active_days > 30 THEN 30 ELSE active_days END * 1.5) + 
                       (avg_completion_rate * 0.4) +
                       (unique_content_watched * 0.8)), 2)
        END as engagement_score,
        
        churn_risk_category,
        
        -- Business intelligence flags
        CASE 
            WHEN ((total_viewing_sessions * 0.3) + 
                  (CASE WHEN active_days > 30 THEN 30 ELSE active_days END * 1.5) + 
                  (avg_completion_rate * 0.4) +
                  (unique_content_watched * 0.8)) >= 75 THEN 'High Value Customer'
            WHEN ((total_viewing_sessions * 0.3) + 
                  (CASE WHEN active_days > 30 THEN 30 ELSE active_days END * 1.5) + 
                  (avg_completion_rate * 0.4) +
                  (unique_content_watched * 0.8)) >= 50 THEN 'Regular Customer'
            ELSE 'At Risk Customer'
        END as customer_value_segment,
        
        CURRENT_TIMESTAMP AS last_updated
        
    FROM engagement_data
)

SELECT * FROM final_summary