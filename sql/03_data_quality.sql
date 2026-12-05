SELECT
    category,

    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE missing_question_id
    ) AS missing_question_ids,

    COUNT(*) FILTER (
        WHERE missing_product_id
    ) AS missing_product_ids,

    COUNT(*) FILTER (
        WHERE missing_question_text
    ) AS missing_question_texts,

    COUNT(*) FILTER (
        WHERE missing_answer_candidate
    ) AS missing_answer_candidates,

    COUNT(*) FILTER (
        WHERE missing_brand
    ) AS missing_brands,

    COUNT(*) FILTER (
        WHERE missing_item_name
    ) AS missing_item_names,

    COUNT(*) FILTER (
        WHERE missing_description_candidate
    ) AS missing_description_candidates,

    COUNT(*) FILTER (
        WHERE missing_bullet_points_candidate
    ) AS missing_bullet_point_candidates,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE NOT missing_question_id
              AND NOT missing_product_id
              AND NOT missing_question_text
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS core_field_completeness_pct

FROM clean.qa_staged

GROUP BY category
ORDER BY total_records DESC;
