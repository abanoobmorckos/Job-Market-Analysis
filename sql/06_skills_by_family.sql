-- Skill flags per posting (CASE), then the share of described postings in each
-- title family that ask for each skill. Families with fewer than 10 described postings are left out.
WITH flags AS (
    SELECT
        p.job_id,
        p.title_family,
        MAX(CASE WHEN s.skill = 'Python'               THEN 1 ELSE 0 END) AS python,
        MAX(CASE WHEN s.skill = 'SQL'                  THEN 1 ELSE 0 END) AS sql,
        MAX(CASE WHEN s.skill = 'Machine Learning'     THEN 1 ELSE 0 END) AS machine_learning,
        MAX(CASE WHEN s.skill = 'LLMs / Generative AI' THEN 1 ELSE 0 END) AS llm_genai,
        MAX(CASE WHEN s.skill IN ('AWS', 'Azure', 'Google Cloud') THEN 1 ELSE 0 END) AS cloud,
        MAX(CASE WHEN s.skill IN ('Docker', 'Kubernetes') THEN 1 ELSE 0 END) AS containers,
        MAX(CASE WHEN s.skill IN ('Excel', 'Power BI', 'Tableau') THEN 1 ELSE 0 END) AS excel_bi_tools
    FROM postings AS p
    LEFT JOIN job_skills AS s ON s.job_id = p.job_id
    WHERE p.has_description = 1
    GROUP BY p.job_id, p.title_family
)
SELECT
    title_family,
    COUNT(*)                                  AS described_postings,
    ROUND(100.0 * AVG(python), 1)             AS python_pct,
    ROUND(100.0 * AVG(sql), 1)                AS sql_pct,
    ROUND(100.0 * AVG(machine_learning), 1)   AS machine_learning_pct,
    ROUND(100.0 * AVG(llm_genai), 1)          AS llm_genai_pct,
    ROUND(100.0 * AVG(cloud), 1)              AS cloud_pct,
    ROUND(100.0 * AVG(containers), 1)         AS docker_kubernetes_pct,
    ROUND(100.0 * AVG(excel_bi_tools), 1)     AS excel_bi_tools_pct
FROM flags
GROUP BY title_family
HAVING COUNT(*) >= 10
ORDER BY described_postings DESC;
