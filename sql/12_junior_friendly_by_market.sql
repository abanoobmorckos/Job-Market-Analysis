-- Junior-friendly data / AI postings per market: level Entry, or asking for 2 years or less.
-- Split by family to show which kinds of roles they are.
SELECT
    m.market,
    p.title_family,
    COUNT(*)                                                    AS junior_friendly,
    SUM(COUNT(*)) OVER (PARTITION BY m.market)                  AS market_total
FROM posting_markets AS m
JOIN postings AS p ON p.job_id = m.job_id
WHERE p.is_data_role = 1
  AND (p.level = 'Entry' OR p.years_required <= 2)
GROUP BY m.market, p.title_family
ORDER BY m.market, junior_friendly DESC;
