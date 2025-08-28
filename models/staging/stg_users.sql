{{ config(materialized='view') }}

WITH source_data AS (
    SELECT * FROM users
),

cleaned_users AS (
    SELECT 
        -- Primary identifiers
        user_id,
        LOWER(TRIM(email)) AS email,
        
        -- Personal information (standardized)
        INITCAP(TRIM(first_name)) AS first_name,
        INITCAP(TRIM(last_name)) AS last_name,
        birth_date::DATE AS birth_date,
        UPPER(TRIM(country)) AS country_code,
        
        -- Account information
        created_at::DATE AS account_created_date,
        subscription_tier,
        
        -- PostgreSQL-compatible age calculation with casting
        EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date::DATE)) AS age,
        CASE 
            WHEN EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date::DATE)) < 18 THEN 'Under 18'
            WHEN EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date::DATE)) BETWEEN 18 AND 24 THEN '18-24'
            WHEN EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date::DATE)) BETWEEN 25 AND 34 THEN '25-34'
            WHEN EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date::DATE)) BETWEEN 35 AND 44 THEN '35-44'
            WHEN EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date::DATE)) BETWEEN 45 AND 54 THEN '45-54'
            WHEN EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date::DATE)) BETWEEN 55 AND 64 THEN '55-64'
            ELSE '65+'
        END AS age_group,
        
        -- Customer lifetime analytics with casting
        (CURRENT_DATE - created_at::DATE) AS account_age_days,
	CASE 
    	    WHEN (CURRENT_DATE - created_at::DATE) <= 30 THEN 'New (0-30 days)'
    	    WHEN (CURRENT_DATE - created_at::DATE) <= 90 THEN 'Recent (31-90 days)'
    	    WHEN (CURRENT_DATE - created_at::DATE) <= 365 THEN 'Established (3-12 months)'
    	    WHEN (CURRENT_DATE - created_at::DATE) <= 730 THEN 'Loyal (1-2 years)'
    	    ELSE 'Veteran (2+ years)'
	END AS user_tenure_category,
        
        -- Regional business intelligence
        CASE 
            WHEN country IN ('US', 'CA', 'MX') THEN 'North America'
            WHEN country IN ('GB', 'FR', 'DE', 'IT', 'ES', 'NL') THEN 'Europe'
            WHEN country IN ('JP', 'KR', 'CN', 'IN', 'AU', 'SG') THEN 'Asia Pacific'
            WHEN country IN ('BR', 'AR', 'CL', 'CO') THEN 'Latin America'
            ELSE 'Other'
        END AS region,
        
        -- Data quality monitoring
        CASE 
            WHEN email IS NULL OR TRIM(email) = '' THEN TRUE
            WHEN first_name IS NULL OR TRIM(first_name) = '' THEN TRUE
            WHEN birth_date IS NULL THEN TRUE
            ELSE FALSE 
        END AS has_data_quality_issues,
        
        CURRENT_TIMESTAMP AS dbt_updated_at
        
    FROM source_data
    WHERE user_id IS NOT NULL
)

SELECT * FROM cleaned_users