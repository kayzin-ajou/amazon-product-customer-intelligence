WITH question_groups AS (

    SELECT
        category,
        asin_id,
        question_id,

        COUNT(*) AS record_count,

        COUNT(DISTINCT question_text)
            AS question_text_versions,

        SUM(answer_count)
            AS answer_objects,

        SUM(valid_answer_count)
            AS valid_answer_entries,

        MAX(distinct_answer_count)
            AS max_distinct_answers_per_record

    FROM clean.qa_staged

    WHERE question_id IS NOT NULL
      AND asin_id IS NOT NULL

    GROUP BY
        category,
        asin_id,
        question_id
)

SELECT
    category,

    SUM(record_count) AS keyed_records,

    COUNT(*) AS unique_question_keys,

    COUNT(*) FILTER (
        WHERE record_count > 1
    ) AS repeated_question_keys,

    SUM(record_count - 1)
        AS additional_records,

    SUM(answer_objects) AS answer_objects,

    SUM(valid_answer_entries) AS valid_answer_entries,

    COUNT(*) FILTER (
        WHERE valid_answer_entries > 0
    ) AS answered_question_keys,

    COUNT(*) FILTER (
        WHERE max_distinct_answers_per_record > 1
    ) AS multiple_answer_keys,

    COUNT(*) FILTER (
        WHERE question_text_versions > 1
    ) AS conflicting_question_keys,

    MAX(record_count)
        AS max_records_per_question,

    MAX(valid_answer_entries)
        AS max_answer_entries_per_question

FROM question_groups

GROUP BY category
ORDER BY keyed_records DESC;
