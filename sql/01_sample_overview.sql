-- Sample overview: where the postings come from and how many have a full description.
-- Only postings with a description can be used for the skill analysis.
SELECT
    source,
    COUNT(*)                                            AS postings,
    SUM(has_description)                                AS with_description,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)  AS share_pct,
    MIN(date_found)                                     AS first_found,
    MAX(date_found)                                     AS last_found
FROM postings
GROUP BY source
ORDER BY postings DESC;
