CREATE OR REPLACE TABLE clean.dim_category AS
SELECT
    ROW_NUMBER() OVER (ORDER BY category) AS category_key,
    category
FROM (
    SELECT DISTINCT category
    FROM clean.qa_staged
);

CREATE OR REPLACE TABLE clean.dim_brand AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY brand_normalized
    ) AS brand_key,
    brand_normalized
FROM (
    SELECT DISTINCT brand_normalized
    FROM clean.qa_staged
    WHERE brand_normalized IS NOT NULL
)
UNION ALL
SELECT 0, NULL::VARCHAR;

CREATE OR REPLACE TABLE clean.dim_product AS
WITH product_profile AS (
    SELECT
        category,
        asin_id,

        COUNT(*) AS source_records,

        COUNT(DISTINCT brand_normalized)
            AS brand_versions,

        COUNT(DISTINCT item_name)
            AS title_versions,

        BOOL_OR(NOT missing_item_name)
            AS has_title,

        BOOL_OR(NOT missing_description_candidate)
            AS has_description,

        BOOL_OR(NOT missing_bullet_points_candidate)
            AS has_bullet_points,

        MAX(bullet_point_count)
            AS max_bullet_points

    FROM clean.qa_staged
    WHERE asin_id IS NOT NULL
    GROUP BY category, asin_id
),

brand_frequency AS (
    SELECT
        category,
        asin_id,
        brand_normalized,
        COUNT(*) AS records
    FROM clean.qa_staged
    WHERE asin_id IS NOT NULL
      AND brand_normalized IS NOT NULL
    GROUP BY category, asin_id, brand_normalized
),

selected_brand AS (
    SELECT *
    FROM brand_frequency
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY category, asin_id
        ORDER BY records DESC, brand_normalized
    ) = 1
)

SELECT
    ROW_NUMBER() OVER (
        ORDER BY p.category, p.asin_id
    ) AS product_key,

    c.category_key,

    COALESCE(b.brand_key, 0) AS brand_key,

    p.asin_id,
    p.source_records,
    p.brand_versions,
    p.title_versions,
    p.has_title,
    p.has_description,
    p.has_bullet_points,
    p.max_bullet_points

FROM product_profile p

JOIN clean.dim_category c
    ON p.category = c.category

LEFT JOIN selected_brand sb
    ON p.category = sb.category
   AND p.asin_id = sb.asin_id

LEFT JOIN clean.dim_brand b
    ON sb.brand_normalized = b.brand_normalized;

CREATE OR REPLACE TABLE clean.fact_questions AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY s.question_id, s.category, s.source_row
    ) AS question_key,

    c.category_key,
    p.product_key,

    s.source_row,
    s.question_id,

    NULLIF(TRIM(s.question_type), '') AS question_type,

    s.answer_count,
    s.valid_answer_count,
    s.distinct_answer_count,

    NOT s.missing_question_text
        AS has_question_text,

    LENGTH(s.question_text)
        AS question_length

FROM clean.qa_staged s

JOIN clean.dim_category c
    ON s.category = c.category

LEFT JOIN clean.dim_product p
    ON c.category_key = p.category_key
   AND s.asin_id = p.asin_id;

CREATE OR REPLACE VIEW clean.fact_answers AS
SELECT
    q.question_key,

    CAST(a.key AS INTEGER) + 1
        AS answer_position,

    json_extract_string(
        a.value, '$.answer_text'
    ) AS answer_text

FROM clean.fact_questions q

JOIN clean.dim_category c
    ON q.category_key = c.category_key

JOIN clean.qa_staged s
    ON c.category = s.category
   AND q.source_row = s.source_row

CROSS JOIN LATERAL json_each(
    CAST(s.answers_json AS JSON)
) AS a;
