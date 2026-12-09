-- Share of described postings that mention any AI / LLM skill, and LLMs specifically, per family.
WITH flags AS (
    SELECT
        p.job_id,
        p.title_family,
        p.is_data_role,
        MAX(CASE WHEN s.skill_group = 'AI / LLM' THEN 1 ELSE 0 END)                  AS any_ai,
        MAX(CASE WHEN s.skill IN ('LLMs / Generative AI', 'RAG', 'LangChain', 'AI Agents', 'Ollama')
                 THEN 1 ELSE 0 END)                                                  AS llm
    FROM postings AS p
    LEFT JOIN job_skills AS s ON s.job_id = p.job_id
    WHERE p.has_description = 1
    GROUP BY p.job_id, p.title_family, p.is_data_role
)
SELECT title_family, COUNT(*) AS described,
       SUM(any_ai) AS any_ai_skill, ROUND(100.0 * AVG(any_ai), 1) AS any_ai_pct,
       SUM(llm) AS llm_skill, ROUND(100.0 * AVG(llm), 1) AS llm_pct
FROM flags
GROUP BY title_family
UNION ALL
SELECT 'ALL data / AI roles', COUNT(*), SUM(any_ai), ROUND(100.0 * AVG(any_ai), 1),
       SUM(llm), ROUND(100.0 * AVG(llm), 1)
FROM flags WHERE is_data_role = 1
UNION ALL
SELECT 'ALL postings', COUNT(*), SUM(any_ai), ROUND(100.0 * AVG(any_ai), 1),
       SUM(llm), ROUND(100.0 * AVG(llm), 1)
FROM flags
ORDER BY described DESC;
