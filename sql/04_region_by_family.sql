-- Which regions have data and AI roles? One row per region, one column per title family.
SELECT
    region,
    SUM(CASE WHEN title_family = 'Data Analyst / BI'          THEN 1 ELSE 0 END) AS data_analyst_bi,
    SUM(CASE WHEN title_family = 'Data Science / ML / AI'     THEN 1 ELSE 0 END) AS data_science_ml_ai,
    SUM(CASE WHEN title_family = 'Data Engineering'           THEN 1 ELSE 0 END) AS data_engineering,
    SUM(CASE WHEN title_family = 'Python Developer'           THEN 1 ELSE 0 END) AS python_developer,
    SUM(CASE WHEN title_family = 'Automation'                 THEN 1 ELSE 0 END) AS automation,
    SUM(CASE WHEN title_family = 'Software / Other Engineering' THEN 1 ELSE 0 END) AS software_other,
    SUM(CASE WHEN title_family = 'Other (non-tech)'           THEN 1 ELSE 0 END) AS non_tech,
    COUNT(*)                                                                     AS total
FROM postings
GROUP BY region
ORDER BY total DESC;
