CREATE OR REPLACE VIEW clean.qa_staged AS
SELECT
    r.category,
    r.source_row,

    NULLIF(TRIM(r.question_id), '') AS question_id,
    NULLIF(TRIM(r.asin_id), '') AS asin_id,

    r.question_text,
    r.answer_text,
    r.answers_json,

    NULLIF(TRIM(r.brand_name), '') AS brand_name,
    LOWER(NULLIF(TRIM(r.brand_name), ''))
        AS brand_normalized,

    NULLIF(TRIM(r.item_name), '') AS item_name,

    r.product_description,
    r.bullet_points,

    r.bullet_point1,
    r.bullet_point2,
    r.bullet_point3,
    r.bullet_point4,
    r.bullet_point5,

    r.question_type,
    r.answer_aggregated,

    r.answer_count,
    r.valid_answer_count,
    r.distinct_answer_count,
    r.bullet_point_count,

    r.extra_fields_json,

    r.question_id IS NULL
        OR TRIM(r.question_id) = ''
        AS missing_question_id,

    r.asin_id IS NULL
        OR TRIM(r.asin_id) = ''
        AS missing_product_id,

    r.question_text IS NULL
        OR TRIM(r.question_text) = ''
        AS missing_question_text,

    r.valid_answer_count = 0
        AS missing_answer_candidate,

    r.brand_name IS NULL
        OR TRIM(r.brand_name) = ''
        AS missing_brand,

    r.item_name IS NULL
        OR TRIM(r.item_name) = ''
        AS missing_item_name,

    r.product_description IS NULL
        OR TRIM(r.product_description) IN ('', '[]', '{}')
        AS missing_description_candidate,

    r.bullet_point_count = 0
        AS missing_bullet_points_candidate

FROM raw.question_answers AS r;
