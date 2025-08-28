{{ config(materialized='view') }}

WITH source_data AS (
    SELECT * FROM viewing_events
),

processed_events AS (
    SELECT 
        -- Primary identifiers
        event_id,
        user_id,
        content_id,
        
        -- PostgreSQL temporal functions with casting
        started_at::TIMESTAMP AS session_start_timestamp,
        started_at::TIMESTAMP::DATE AS session_date,
        EXTRACT(HOUR FROM started_at::TIMESTAMP) AS session_hour,
        EXTRACT(DOW FROM started_at::TIMESTAMP) AS day_of_week,
        CASE 
            WHEN EXTRACT(DOW FROM started_at::TIMESTAMP) IN (0, 6) THEN 'Weekend'
            ELSE 'Weekday'
        END AS day_type,
        
        -- Viewing behavior metrics
        watch_duration_minutes,
        completion_percentage,
        
        -- Engagement scoring
        CASE 
            WHEN completion_percentage >= 90 THEN 'Completed'
            WHEN completion_percentage >= 70 THEN 'High Engagement'
            WHEN completion_percentage >= 30 THEN 'Medium Engagement'
            WHEN completion_percentage >= 10 THEN 'Low Engagement'
            ELSE 'Abandoned'
        END AS engagement_level,
        
        -- Technical metadata
        device_type,
        quality AS video_quality,
        
        -- Session categorization
        CASE 
            WHEN watch_duration_minutes >= 120 THEN 'Binge Session (2+ hours)'
            WHEN watch_duration_minutes >= 60 THEN 'Extended Session (1-2 hours)'
            WHEN watch_duration_minutes >= 30 THEN 'Standard Session (30-60 min)'
            WHEN watch_duration_minutes >= 10 THEN 'Short Session (10-30 min)'
            ELSE 'Quick Sample (<10 min)'
        END AS session_type,
        
        -- Time-based patterns
        CASE 
            WHEN EXTRACT(HOUR FROM started_at::TIMESTAMP) BETWEEN 6 AND 11 THEN 'Morning (6-11 AM)'
            WHEN EXTRACT(HOUR FROM started_at::TIMESTAMP) BETWEEN 12 AND 17 THEN 'Afternoon (12-5 PM)'
            WHEN EXTRACT(HOUR FROM started_at::TIMESTAMP) BETWEEN 18 AND 22 THEN 'Prime Time (6-10 PM)'
            ELSE 'Late Night (11 PM - 5 AM)'
        END AS viewing_time_block,
        
        -- Engagement score calculation
        CASE 
            WHEN completion_percentage >= 70 THEN 1.0
            WHEN completion_percentage >= 50 THEN 0.7
            WHEN completion_percentage >= 30 THEN 0.4
            WHEN completion_percentage >= 10 THEN 0.2
            ELSE 0.0
        END AS engagement_score,
        
        CURRENT_TIMESTAMP AS dbt_updated_at
        
    FROM source_data
    WHERE 
        user_id IS NOT NULL 
        AND content_id IS NOT NULL
        AND started_at IS NOT NULL
)

SELECT * FROM processed_events