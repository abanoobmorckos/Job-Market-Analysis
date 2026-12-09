-- Postings by region of the job location, split by source type.
-- Remote boards (Jobicy, Remotive) list the regions a remote worker may live in;
-- LinkedIn alerts list the office city.
SELECT
    region,
    COUNT(*)                                                    AS postings,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)          AS share_pct,
    SUM(CASE WHEN source = 'LinkedIn Email' THEN 1 ELSE 0 END)  AS from_linkedin_alerts,
    SUM(CASE WHEN source <> 'LinkedIn Email' THEN 1 ELSE 0 END) AS from_remote_boards
FROM postings
GROUP BY region
ORDER BY postings DESC;
