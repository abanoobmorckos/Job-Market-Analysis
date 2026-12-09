-- Seniority of data / AI postings open to each market.
-- Level comes from the title, then the source's own level field, then years of experience
-- in the description. Shares are of postings whose level is known.
SELECT
    m.market,
    COUNT(*)                                                             AS data_ai_postings,
    SUM(CASE WHEN p.level <> 'Unknown' THEN 1 ELSE 0 END)                AS level_known,
    SUM(CASE WHEN p.level = 'Entry'  THEN 1 ELSE 0 END)                  AS entry,
    SUM(CASE WHEN p.level = 'Mid'    THEN 1 ELSE 0 END)                  AS mid,
    SUM(CASE WHEN p.level = 'Senior' THEN 1 ELSE 0 END)                  AS senior,
    ROUND(100.0 * SUM(CASE WHEN p.level = 'Entry' THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN p.level <> 'Unknown' THEN 1 ELSE 0 END), 0), 1) AS entry_pct_of_known,
    ROUND(100.0 * SUM(CASE WHEN p.level = 'Senior' THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN p.level <> 'Unknown' THEN 1 ELSE 0 END), 0), 1) AS senior_pct_of_known
FROM posting_markets AS m
JOIN postings AS p ON p.job_id = m.job_id
WHERE p.is_data_role = 1
GROUP BY m.market
ORDER BY m.market;
