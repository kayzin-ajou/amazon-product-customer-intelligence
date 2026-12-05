CREATE OR REPLACE VIEW analytics.metadata_analysis AS
WITH classified_products AS (
    SELECT
        *,

        CASE
            WHEN has_description AND has_bullet_points
                THEN 'Both fields present'
            WHEN has_description
                THEN 'Description only'
            WHEN has_bullet_points
                THEN 'Bullet points only'
            ELSE 'Both fields missing'
        END AS metadata_group

    FROM analytics.product_metrics
)

SELECT
    category,
    metadata_group,

    COUNT(*) AS products,

    SUM(questions) AS questions,

    ROUND(AVG(questions), 2)
        AS avg_questions_per_product,

    MEDIAN(questions)
        AS median_questions_per_product,

    QUANTILE_CONT(questions, 0.90)
        AS p90_questions_per_product,

    ROUND(
        100.0 * SUM(answered_questions) /
        NULLIF(SUM(questions), 0), 2
    ) AS answer_availability_pct,

    ROUND(
        SUM(valid_answers) * 1.0 /
        NULLIF(SUM(questions), 0), 2
    ) AS answers_per_question,

    ROUND(
        100.0 * COUNT(*) /
        NULLIF(
            SUM(COUNT(*)) OVER (
                PARTITION BY category
            ), 0
        ), 2
    ) AS product_share_pct

FROM classified_products
GROUP BY category, metadata_group;
