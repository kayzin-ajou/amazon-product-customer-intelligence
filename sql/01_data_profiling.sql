SELECT
    category,
    COUNT(*) AS total_records,
    COUNT(DISTINCT NULLIF(TRIM(question_id), ''))
        AS unique_questions,
    COUNT(DISTINCT NULLIF(TRIM(asin_id), ''))
        AS unique_products,
    COUNT(DISTINCT NULLIF(TRIM(brand_name), ''))
        AS unique_brand_labels,
    COUNT(*) FILTER (
        WHERE question_text IS NULL
           OR TRIM(question_text) = ''
    ) AS missing_questions,
    COUNT(*) FILTER (
        WHERE answer_text IS NULL
           OR TRIM(answer_text) = ''
    ) AS missing_answers,
    COUNT(*) FILTER (
        WHERE asin_id IS NULL
           OR TRIM(asin_id) = ''
    ) AS missing_product_ids,
    COUNT(*) FILTER (
        WHERE brand_name IS NULL
           OR TRIM(brand_name) = ''
    ) AS missing_brands,
    COUNT(*) FILTER (
        WHERE product_description IS NULL
           OR TRIM(product_description) IN ('', '[]', '{}')
    ) AS missing_descriptions,
    COUNT(*) FILTER (
        WHERE bullet_points IS NULL
           OR TRIM(bullet_points) IN ('', '[]', '{}')
    ) AS missing_bullet_points
FROM raw.question_answers
GROUP BY category
ORDER BY total_records DESC;
