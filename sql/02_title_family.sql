-- Postings by job-title family (rules in src/classify.py), with share of all postings.
SELECT
    title_family,
    MAX(is_data_role)                                   AS is_data_role,
    COUNT(*)                                            AS postings,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)  AS share_pct,
    SUM(has_description)                                AS with_description,
    SUM(CASE WHEN source = 'LinkedIn Email' THEN 1 ELSE 0 END) AS onsite_alerts,
    SUM(CASE WHEN source <> 'LinkedIn Email' THEN 1 ELSE 0 END) AS remote_boards
FROM postings
GROUP BY title_family
ORDER BY postings DESC;
