-- Skill frequency in postings that have a description (LinkedIn alert emails have none).
-- pct_of_described = share of described postings that mention the skill at least once.
-- skill_list: 'base' = alias list from the AI Job Hunter matcher, 'extra' = added tools.
WITH described AS (
    SELECT COUNT(*) AS n FROM postings WHERE has_description = 1
)
SELECT
    RANK() OVER (ORDER BY COUNT(DISTINCT s.job_id) DESC)          AS rank,
    s.skill,
    s.skill_list,
    COUNT(DISTINCT s.job_id)                                      AS postings,
    ROUND(100.0 * COUNT(DISTINCT s.job_id) / (SELECT n FROM described), 1) AS pct_of_described
FROM job_skills AS s
GROUP BY s.skill, s.skill_list
ORDER BY postings DESC, s.skill;
