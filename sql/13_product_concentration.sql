CREATE OR REPLACE VIEW analytics.product_concentration AS
SELECT
    category,

    COUNT(*) AS products,

    SUM(questions) AS linked_questions,

    COUNT(*) FILTER (
        WHERE category_position <=
            CEIL(category_product_count * 0.10)
    ) AS top_10pct_product_count,

    SUM(questions) FILTER (
        WHERE category_position <=
            CEIL(category_product_count * 0.10)
    ) AS top_10pct_questions,

    ROUND(
        100.0 * SUM(questions) FILTER (
            WHERE category_position <=
                CEIL(category_product_count * 0.10)
        ) / NULLIF(SUM(questions), 0), 2
    ) AS top_10pct_question_share,

    ROUND(
        100.0 * SUM(questions) FILTER (
            WHERE category_position <=
                CEIL(category_product_count * 0.20)
        ) / NULLIF(SUM(questions), 0), 2
    ) AS top_20pct_question_share,

    MIN(category_position) FILTER (
        WHERE cumulative_question_share_pct >= 80
    ) AS products_to_reach_80pct,

    ROUND(
        100.0 * MIN(category_position) FILTER (
            WHERE cumulative_question_share_pct >= 80
        ) / NULLIF(COUNT(*), 0), 2
    ) AS product_share_to_reach_80pct,

    MEDIAN(questions)
        AS median_questions_per_product,

    QUANTILE_CONT(questions, 0.90)
        AS p90_questions,

    QUANTILE_CONT(questions, 0.95)
        AS p95_questions,

    MAX(questions)
        AS maximum_questions

FROM analytics.product_metrics
GROUP BY category;
