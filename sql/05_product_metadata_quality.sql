WITH product_profiles AS (

    SELECT
        category,
        asin_id,

        COUNT(*) AS record_count,

        COUNT(DISTINCT question_id)
            AS unique_questions,

        COUNT(DISTINCT brand_name)
            AS brand_label_versions,

        COUNT(DISTINCT brand_normalized)
            AS normalized_brand_versions,

        COUNT(DISTINCT item_name)
            AS product_title_versions,

        COUNT(*) FILTER (
            WHERE missing_brand
        ) AS missing_brand_records

    FROM clean.qa_staged

    WHERE asin_id IS NOT NULL

    GROUP BY
        category,
        asin_id
)

SELECT
    category,

    COUNT(*) AS unique_products,

    COUNT(*) FILTER (
        WHERE brand_label_versions = 0
    ) AS products_without_brand,

    COUNT(*) FILTER (
        WHERE brand_label_versions > 1
    ) AS products_with_brand_variations,

    COUNT(*) FILTER (
        WHERE normalized_brand_versions > 1
    ) AS products_with_brand_conflicts,

    COUNT(*) FILTER (
        WHERE product_title_versions > 1
    ) AS products_with_title_variations,

    ROUND(AVG(unique_questions), 2)
        AS avg_questions_per_product,

    MEDIAN(unique_questions)
        AS median_questions_per_product,

    MAX(unique_questions)
        AS max_questions_per_product

FROM product_profiles

GROUP BY category
ORDER BY unique_products DESC;
