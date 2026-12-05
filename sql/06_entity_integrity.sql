WITH product_overlap AS (

    SELECT
        asin_id,
        COUNT(DISTINCT category) AS category_count

    FROM clean.qa_staged

    WHERE asin_id IS NOT NULL
    GROUP BY asin_id

),

question_overlap AS (

    SELECT
        question_id,
        COUNT(DISTINCT asin_id) AS product_count,
        COUNT(DISTINCT category) AS category_count

    FROM clean.qa_staged

    WHERE question_id IS NOT NULL
      AND asin_id IS NOT NULL

    GROUP BY question_id

)

SELECT
    (
        SELECT COUNT(*)
        FROM product_overlap
    ) AS global_unique_products,

    (
        SELECT COUNT(*)
        FROM product_overlap
        WHERE category_count > 1
    ) AS products_in_multiple_categories,

    (
        SELECT COUNT(*)
        FROM question_overlap
    ) AS global_unique_question_ids_with_products,

    (
        SELECT COUNT(*)
        FROM question_overlap
        WHERE product_count > 1
    ) AS question_ids_in_multiple_products,

    (
        SELECT COUNT(*)
        FROM question_overlap
        WHERE category_count > 1
    ) AS question_ids_in_multiple_categories;
