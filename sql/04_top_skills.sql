-- Skill frequency in postings with a description: in all of them and in data / AI roles only.
WITH totals AS (
    SELECT SUM(has_description) AS described,
           SUM(CASE WHEN has_description = 1 AND is_data_role = 1 THEN 1 ELSE 0 END) AS described_data
    FROM postings
)
SELECT
    RANK() OVER (ORDER BY SUM(p.is_data_role) DESC)                     AS rank_in_data_roles,
    s.skill,
    s.skill_group,
    SUM(p.is_data_role)                                                 AS data_ai_postings,
    ROUND(100.0 * SUM(p.is_data_role) / (SELECT described_data FROM totals), 1) AS pct_of_data_ai,
    COUNT(*)                                                            AS all_postings,
    ROUND(100.0 * COUNT(*) / (SELECT described FROM totals), 1)         AS pct_of_all,
    (SELECT described_data FROM totals)                                 AS n_data_ai_described,
    (SELECT described FROM totals)                                      AS n_all_described
FROM job_skills AS s
JOIN postings AS p ON p.job_id = s.job_id
GROUP BY s.skill, s.skill_group
ORDER BY data_ai_postings DESC, all_postings DESC;
