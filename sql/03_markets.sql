-- Postings open to each target market (EG = Egypt, AE = UAE, CY = Cyprus).
-- A posting can be open to several markets (rules in classify.markets).
-- onsite = located in the country (LinkedIn alerts); remote = remote job open to its residents.
SELECT
    m.market,
    COUNT(*)                                                          AS postings,
    SUM(p.is_data_role)                                               AS data_ai_roles,
    ROUND(100.0 * SUM(p.is_data_role) / COUNT(*), 1)                  AS data_ai_share_pct,
    SUM(CASE WHEN p.source = 'LinkedIn Email' THEN 1 ELSE 0 END)      AS onsite,
    SUM(CASE WHEN p.source <> 'LinkedIn Email' THEN 1 ELSE 0 END)     AS remote,
    SUM(CASE WHEN p.source = 'LinkedIn Email' AND p.is_data_role = 1 THEN 1 ELSE 0 END) AS onsite_data_ai,
    SUM(CASE WHEN p.source <> 'LinkedIn Email' AND p.is_data_role = 1 THEN 1 ELSE 0 END) AS remote_data_ai
FROM posting_markets AS m
JOIN postings AS p ON p.job_id = m.job_id
GROUP BY m.market
ORDER BY postings DESC;
