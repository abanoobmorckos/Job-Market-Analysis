-- Top 8 skills in data / AI postings open to each market (postings with a description).
WITH market_n AS (
    SELECT m.market, COUNT(*) AS n
    FROM posting_markets AS m
    JOIN postings AS p ON p.job_id = m.job_id
    WHERE p.is_data_role = 1 AND p.has_description = 1
    GROUP BY m.market
),
counts AS (
    SELECT m.market, s.skill, COUNT(*) AS postings
    FROM posting_markets AS m
    JOIN postings AS p ON p.job_id = m.job_id
    JOIN job_skills AS s ON s.job_id = p.job_id
    WHERE p.is_data_role = 1
    GROUP BY m.market, s.skill
),
ranked AS (
    SELECT c.*, n.n,
           ROW_NUMBER() OVER (PARTITION BY c.market ORDER BY c.postings DESC, c.skill) AS rn
    FROM counts AS c
    JOIN market_n AS n ON n.market = c.market
)
SELECT market, n, rn AS rank, skill, postings, ROUND(100.0 * postings / n, 1) AS pct
FROM ranked
WHERE rn <= 8
ORDER BY market, rn;
