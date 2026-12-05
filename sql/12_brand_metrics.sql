CREATE OR REPLACE VIEW analytics.brand_metrics AS
WITH brand_summary AS (
    SELECT
        category,
        brand_key,
        brand_normalized,

        COUNT(*) AS products,

        SUM(questions) AS questions,
        SUM(valid_answers) AS valid_answers,

        SUM(answered_questions)
            AS answered_questions,

        MEDIAN(questions)
            AS median_questions_per_product,

        COUNT(*) FILTER (
            WHERE has_description
        ) AS products_with_description,

        COUNT(*) FILTER (
            WHERE has_bullet_points
        ) AS products_with_bullet_points,

        COUNT(*) FILTER (
            WHERE missing_content_fields > 0
        ) AS products_with_missing_content

    FROM analytics.product_metrics

    GROUP BY
        category,
        brand_key,
        brand_normalized
)

SELECT
    *,

    ROUND(
        questions * 1.0 /
        NULLIF(products, 0), 2
    ) AS questions_per_product,

    ROUND(
        valid_answers * 1.0 /
        NULLIF(questions, 0), 2
    ) AS answers_per_question,

    ROUND(
        100.0 * answered_questions /
        NULLIF(questions, 0), 2
    ) AS answer_availability_pct,

    ROUND(
        100.0 * products_with_description /
        NULLIF(products, 0), 2
    ) AS description_completeness_pct,

    ROUND(
        100.0 * products_with_bullet_points /
        NULLIF(products, 0), 2
    ) AS bullet_point_completeness_pct,

    products >= 20 AND brand_key <> 0
        AS eligible_for_brand_comparison,

    DENSE_RANK() OVER (
        PARTITION BY category
        ORDER BY questions DESC
    ) AS category_question_volume_rank

FROM brand_summary;
