-- Postings by job-title family (keyword rules in src/classify.py), with share of all postings.
SELECT
    title_family,
    COUNT(*)                                            AS postings,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)  AS share_pct,
    SUM(CASE WHEN source = 'LinkedIn Email' THEN 1 ELSE 0 END) AS from_linkedin_alerts,
    SUM(CASE WHEN source <> 'LinkedIn Email' THEN 1 ELSE 0 END) AS from_remote_boards
FROM postings
GROUP BY title_family
ORDER BY postings DESC;
