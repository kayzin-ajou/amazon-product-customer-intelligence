CREATE OR REPLACE VIEW analytics.product_metrics AS
WITH product_questions AS (
    SELECT
        product_key,

        COUNT(*) AS questions,

        SUM(valid_answer_count)
            AS valid_answers,

        COUNT(*) FILTER (
            WHERE valid_answer_count > 0
        ) AS answered_questions,

        COUNT(*) FILTER (
            WHERE valid_answer_count > 1
        ) AS multiple_answer_questions,

        AVG(valid_answer_count)
            AS avg_answers

    FROM clean.fact_questions
    WHERE product_key IS NOT NULL
    GROUP BY product_key
),

base AS (
    SELECT
        p.product_key,
        p.asin_id,
        c.category,

        p.brand_key,
        b.brand_normalized,

        q.questions,
        q.valid_answers,
        q.answered_questions,
        q.multiple_answer_questions,

        ROUND(q.avg_answers, 2)
            AS answers_per_question,

        p.has_title,
        p.has_description,
        p.has_bullet_points,
        p.max_bullet_points,
        p.brand_versions,
        p.title_versions,

        CAST(NOT p.has_description AS INTEGER)
        + CAST(NOT p.has_bullet_points AS INTEGER)
            AS missing_content_fields

    FROM clean.dim_product p
    JOIN clean.dim_category c USING (category_key)
    JOIN clean.dim_brand b USING (brand_key)
    JOIN product_questions q USING (product_key)
)

SELECT
    *,

    DENSE_RANK() OVER (
        PARTITION BY category
        ORDER BY questions DESC
    ) AS category_question_rank,

    ROW_NUMBER() OVER (
        PARTITION BY category
        ORDER BY questions DESC, product_key
    ) AS category_position,

    COUNT(*) OVER (
        PARTITION BY category
    ) AS category_product_count,

    ROUND(
        100.0 * CUME_DIST() OVER (
            PARTITION BY category
            ORDER BY questions
        ), 2
    ) AS question_percentile,

    ROUND(
        100.0 * questions /
        NULLIF(
            SUM(questions) OVER (
                PARTITION BY category
            ), 0
        ), 4
    ) AS category_question_share_pct,

    ROUND(
        100.0 * SUM(questions) OVER (
            PARTITION BY category
            ORDER BY questions DESC, product_key
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) /
        NULLIF(
            SUM(questions) OVER (
                PARTITION BY category
            ), 0
        ), 2
    ) AS cumulative_question_share_pct

FROM base;
