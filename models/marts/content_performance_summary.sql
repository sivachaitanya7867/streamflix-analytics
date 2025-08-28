{{ config(materialized='table') }}

WITH content_metrics AS (
    SELECT 
        c.content_id,
        c.title,
        c.content_type,
        c.genre,
        c.quality_tier,
        c.budget_tier,
        c.release_year,
        
        -- Viewing metrics from events
        COUNT(ve.event_id) as total_views,
        COUNT(DISTINCT ve.user_id) as unique_viewers,
        AVG(ve.completion_percentage) as avg_completion_rate,
        SUM(ve.watch_duration_minutes) as total_watch_minutes,
        AVG(ve.engagement_score) as avg_engagement_score,
        
        -- Performance indicators
        COUNT(CASE WHEN ve.engagement_level = 'Completed' THEN 1 END) as completed_views,
        COUNT(CASE WHEN ve.engagement_level = 'Abandoned' THEN 1 END) as abandoned_views
        
    FROM {{ ref('stg_content') }} c
    LEFT JOIN {{ ref('stg_viewing_events') }} ve ON c.content_id = ve.content_id
    GROUP BY c.content_id, c.title, c.content_type, c.genre, c.quality_tier, c.budget_tier, c.release_year
),

content_rankings AS (
    SELECT *,
        -- Content performance scoring
        CASE 
            WHEN total_views = 0 THEN 0
            ELSE ROUND((avg_completion_rate * 0.4) + 
                      (avg_engagement_score * 60 * 0.3) + 
                      ((completed_views * 100.0 / total_views) * 0.3), 2)
        END as content_performance_score,
        
        -- Content classification
        CASE 
            WHEN total_views >= 1000 AND avg_completion_rate >= 70 THEN 'Hit Content'
            WHEN total_views >= 500 AND avg_completion_rate >= 50 THEN 'Popular Content'
            WHEN total_views >= 100 THEN 'Standard Content'
            ELSE 'Underperforming Content'
        END as performance_category,
        
        CURRENT_TIMESTAMP as last_updated
        
    FROM content_metrics
)

SELECT * FROM content_rankings
ORDER BY content_performance_score DESC