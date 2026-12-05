SELECT
    category,

    COALESCE(
        NULLIF(TRIM(question_type), ''),
        'Missing'
    ) AS question_type,

    COUNT(*) AS question_records,

    SUM(valid_answer_count)
        AS valid_answer_entries,

    ROUND(
        AVG(valid_answer_count), 2
    ) AS avg_answers,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE valid_answer_count > 0
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS answer_availability_pct

FROM clean.qa_staged

GROUP BY 1, 2
ORDER BY category, question_records DESC;
