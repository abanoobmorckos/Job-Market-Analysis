-- Top 6 skills in each data / AI title family (postings with a description).
-- n = described postings in the family; small n means the ranking is not reliable.
WITH family_n AS (
    SELECT title_family, COUNT(*) AS n
    FROM postings
    WHERE is_data_role = 1 AND has_description = 1
    GROUP BY title_family
),
counts AS (
    SELECT p.title_family, s.skill, COUNT(*) AS postings
    FROM job_skills AS s
    JOIN postings AS p ON p.job_id = s.job_id
    WHERE p.is_data_role = 1
    GROUP BY p.title_family, s.skill
),
ranked AS (
    SELECT c.*, f.n,
           ROW_NUMBER() OVER (PARTITION BY c.title_family ORDER BY c.postings DESC, c.skill) AS rn
    FROM counts AS c
    JOIN family_n AS f ON f.title_family = c.title_family
)
SELECT title_family, n, rn AS rank, skill, postings, ROUND(100.0 * postings / n, 1) AS pct
FROM ranked
WHERE rn <= 6
ORDER BY n DESC, title_family, rn;
