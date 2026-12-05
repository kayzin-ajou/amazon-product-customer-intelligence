CREATE OR REPLACE VIEW analytics.category_metrics AS
WITH question_metrics AS (
    SELECT
        category_key,

        COUNT(*) AS questions,

        SUM(answer_count)
            AS answer_objects,

        SUM(valid_answer_count)
            AS valid_answers,

        COUNT(*) FILTER (
            WHERE valid_answer_count > 0
        ) AS answered_questions,

        COUNT(*) FILTER (
            WHERE valid_answer_count > 1
        ) AS multiple_answer_questions,

        COUNT(*) FILTER (
            WHERE product_key IS NOT NULL
        ) AS linked_questions,

        AVG(question_length) FILTER (
            WHERE has_question_text
        ) AS avg_question_length

    FROM clean.fact_questions
    GROUP BY category_key
),

product_metrics AS (
    SELECT
        category_key,

        COUNT(*) AS products,

        COUNT(DISTINCT brand_key) FILTER (
            WHERE brand_key <> 0
        ) AS known_brand_labels,

        COUNT(*) FILTER (
            WHERE brand_key <> 0
        ) AS products_with_brand,

        COUNT(*) FILTER (
            WHERE has_description
        ) AS products_with_description,

        COUNT(*) FILTER (
            WHERE has_bullet_points
        ) AS products_with_bullet_points,

        COUNT(*) FILTER (
            WHERE NOT has_description
              AND NOT has_bullet_points
        ) AS products_without_content_fields,

        COUNT(*) FILTER (
            WHERE brand_versions > 1
        ) AS products_with_brand_conflicts

    FROM clean.dim_product
    GROUP BY category_key
)

SELECT
    c.category,

    q.questions,
    p.products,
    p.known_brand_labels,

    q.answer_objects,
    q.valid_answers,
    q.answered_questions,
    q.multiple_answer_questions,
    q.linked_questions,

    ROUND(
        q.linked_questions * 1.0 /
        NULLIF(p.products, 0), 2
    ) AS questions_per_product,

    ROUND(
        q.valid_answers * 1.0 /
        NULLIF(q.questions, 0), 2
    ) AS answers_per_question,

    ROUND(
        100.0 * q.answered_questions /
        NULLIF(q.questions, 0), 2
    ) AS answer_availability_pct,

    ROUND(
        100.0 * q.multiple_answer_questions /
        NULLIF(q.questions, 0), 2
    ) AS multiple_answer_pct,

    ROUND(
        100.0 * p.products_with_brand /
        NULLIF(p.products, 0), 2
    ) AS brand_completeness_pct,

    ROUND(
        100.0 * p.products_with_description /
        NULLIF(p.products, 0), 2
    ) AS description_completeness_pct,

    ROUND(
        100.0 * p.products_with_bullet_points /
        NULLIF(p.products, 0), 2
    ) AS bullet_point_completeness_pct,

    p.products_without_content_fields,
    p.products_with_brand_conflicts,

    ROUND(q.avg_question_length, 2)
        AS avg_question_length,

    ROUND(
        100.0 * q.questions /
        NULLIF(SUM(q.questions) OVER (), 0), 2
    ) AS question_share_pct

FROM clean.dim_category c
JOIN question_metrics q USING (category_key)
JOIN product_metrics p USING (category_key);
