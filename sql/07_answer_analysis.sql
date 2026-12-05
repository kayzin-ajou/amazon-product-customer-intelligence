SELECT
    category,

    COUNT(*) AS question_records,

    SUM(answer_count) AS total_answer_objects,

    SUM(valid_answer_count)
        AS valid_answer_entries,

    COUNT(*) FILTER (
        WHERE valid_answer_count > 0
    ) AS answered_questions,

    COUNT(*) FILTER (
        WHERE valid_answer_count = 0
    ) AS unanswered_question_records,

    COUNT(*) FILTER (
        WHERE valid_answer_count > 1
    ) AS questions_with_multiple_answers,

    COUNT(*) FILTER (
        WHERE distinct_answer_count > 1
    ) AS questions_with_distinct_answers,

    ROUND(
        AVG(valid_answer_count), 2
    ) AS avg_answers_per_question,

    MEDIAN(valid_answer_count)
        AS median_answers_per_question,

    MAX(valid_answer_count)
        AS max_answers_per_question,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE valid_answer_count > 0
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS answer_availability_pct,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE valid_answer_count > 1
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS multiple_answer_pct

FROM clean.qa_staged

GROUP BY category
ORDER BY question_records DESC;
