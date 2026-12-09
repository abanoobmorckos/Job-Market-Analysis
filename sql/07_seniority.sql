-- Seniority stated in the job title, per title family.
-- Most titles state no level, so 'Not stated' is the largest group.
SELECT
    title_family,
    COUNT(*)                                                                   AS postings,
    SUM(CASE WHEN seniority = 'Junior / Entry' THEN 1 ELSE 0 END)              AS junior_entry,
    SUM(CASE WHEN seniority = 'Senior / Lead'  THEN 1 ELSE 0 END)              AS senior_lead,
    SUM(CASE WHEN seniority = 'Not stated'     THEN 1 ELSE 0 END)              AS not_stated,
    ROUND(100.0 * AVG(CASE WHEN seniority = 'Senior / Lead' THEN 1.0 ELSE 0 END), 1) AS senior_pct
FROM postings
GROUP BY title_family
UNION ALL
SELECT 'ALL', COUNT(*),
       SUM(CASE WHEN seniority = 'Junior / Entry' THEN 1 ELSE 0 END),
       SUM(CASE WHEN seniority = 'Senior / Lead'  THEN 1 ELSE 0 END),
       SUM(CASE WHEN seniority = 'Not stated'     THEN 1 ELSE 0 END),
       ROUND(100.0 * AVG(CASE WHEN seniority = 'Senior / Lead' THEN 1.0 ELSE 0 END), 1)
FROM postings
ORDER BY postings DESC;
