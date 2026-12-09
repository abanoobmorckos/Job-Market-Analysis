-- Salary data: how many postings have any salary text, and the structured salaries
-- (Himalayas) by currency, period and family. Most postings publish no salary.
SELECT
    'any salary text'                    AS kind,
    NULL AS currency, NULL AS period, NULL AS title_family,
    SUM(has_salary_text)                 AS postings,
    COUNT(*)                             AS out_of,
    NULL AS avg_low, NULL AS avg_high, NULL AS lowest, NULL AS highest
FROM postings
UNION ALL
SELECT
    'structured',
    salary_currency, salary_period,
    CASE WHEN is_data_role = 1 THEN title_family ELSE 'Non-data roles' END,
    COUNT(*), NULL,
    ROUND(AVG(salary_min), 0), ROUND(AVG(salary_max), 0), MIN(salary_min), MAX(salary_max)
FROM postings
WHERE salary_currency IS NOT NULL
GROUP BY salary_currency, salary_period,
         CASE WHEN is_data_role = 1 THEN title_family ELSE 'Non-data roles' END
ORDER BY kind, postings DESC;
