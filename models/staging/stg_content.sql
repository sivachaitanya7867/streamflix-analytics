{{ config(materialized='view') }}

WITH source_data AS (
    SELECT * FROM content
),

enriched_content AS (
    SELECT 
        -- Primary identifiers
        content_id,
        TRIM(title) AS title,
        content_type,
        genre,
        
        -- Release and performance data
        release_year,
        runtime_minutes,
        rating,
        production_budget,
        added_to_platform,
        
        -- Content categorization
        CASE 
            WHEN release_year >= 2020 THEN 'Current (2020+)'
            WHEN release_year >= 2010 THEN 'Recent (2010-2019)'
            WHEN release_year >= 2000 THEN 'Modern (2000-2009)'
            WHEN release_year >= 1990 THEN 'Classic (1990s)'
            ELSE 'Vintage (Pre-1990)'
        END AS content_era,
        
        -- Runtime categorization
        CASE 
            WHEN runtime_minutes <= 90 THEN 'Short (≤90 min)'
            WHEN runtime_minutes <= 120 THEN 'Standard (91-120 min)'
            WHEN runtime_minutes <= 150 THEN 'Long (121-150 min)'
            ELSE 'Epic (150+ min)'
        END AS runtime_category,
        
        -- Quality tiers
        CASE 
            WHEN rating >= 8.0 THEN 'Excellent (8.0+)'
            WHEN rating >= 7.0 THEN 'Very Good (7.0-7.9)'
            WHEN rating >= 6.0 THEN 'Good (6.0-6.9)'
            WHEN rating >= 5.0 THEN 'Average (5.0-5.9)'
            ELSE 'Below Average (<5.0)'
        END AS quality_tier,
        
        -- Budget analysis
        CASE 
            WHEN production_budget >= 100000000 THEN 'Blockbuster ($100M+)'
            WHEN production_budget >= 50000000 THEN 'High Budget ($50-100M)'
            WHEN production_budget >= 20000000 THEN 'Medium Budget ($20-50M)'
            WHEN production_budget >= 5000000 THEN 'Low Budget ($5-20M)'
            ELSE 'Independent (<$5M)'
        END AS budget_tier,
        
        CURRENT_TIMESTAMP AS dbt_updated_at
        
    FROM source_data
    WHERE content_id IS NOT NULL
)

SELECT * FROM enriched_content