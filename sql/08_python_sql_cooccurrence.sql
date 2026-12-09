-- Which skills appear together with Python and with SQL in data / AI postings?
-- pct = share of the anchor's postings that also mention the skill.
WITH data_skills AS (
    SELECT s.job_id, s.skill
    FROM job_skills AS s
    JOIN postings AS p ON p.job_id = s.job_id
    WHERE p.is_data_role = 1
),
anchors AS (
    SELECT skill AS anchor, COUNT(*) AS anchor_n
    FROM data_skills
    WHERE skill IN ('Python', 'SQL')
    GROUP BY skill
),
pairs AS (
    SELECT a.skill AS anchor, b.skill AS other, COUNT(*) AS together
    FROM data_skills AS a
    JOIN data_skills AS b ON b.job_id = a.job_id AND b.skill <> a.skill
    WHERE a.skill IN ('Python', 'SQL')
    GROUP BY a.skill, b.skill
),
ranked AS (
    SELECT p.anchor, n.anchor_n, p.other, p.together,
           ROW_NUMBER() OVER (PARTITION BY p.anchor ORDER BY p.together DESC, p.other) AS rn
    FROM pairs AS p
    JOIN anchors AS n ON n.anchor = p.anchor
)
SELECT anchor, anchor_n, rn AS rank, other AS skill, together,
       ROUND(100.0 * together / anchor_n, 1) AS pct
FROM ranked
WHERE rn <= 10
ORDER BY anchor, rn;
