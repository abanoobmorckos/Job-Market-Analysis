-- Years of experience asked for in described data / AI postings ("N years ... experience").
SELECT
    CASE
        WHEN years_required IS NULL THEN '4. not stated'
        WHEN years_required <= 2    THEN '1. 0-2 years'
        WHEN years_required <= 4    THEN '2. 3-4 years'
        ELSE                             '3. 5+ years'
    END                                                   AS years_bucket,
    COUNT(*)                                              AS postings,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)    AS share_pct
FROM postings
WHERE is_data_role = 1 AND has_description = 1
GROUP BY years_bucket
ORDER BY years_bucket;
