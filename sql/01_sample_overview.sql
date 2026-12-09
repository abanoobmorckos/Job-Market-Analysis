-- Sample overview: where the postings come from, how many have a full description
-- (needed for skills and years of experience) and how many are data / AI roles.
SELECT
    source,
    COUNT(*)                                            AS postings,
    SUM(has_description)                                AS with_description,
    SUM(is_data_role)                                   AS data_ai_roles,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)  AS share_pct,
    MIN(date_found)                                     AS first_found,
    MAX(date_found)                                     AS last_found
FROM postings
GROUP BY source
ORDER BY postings DESC;
