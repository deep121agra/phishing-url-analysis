-- Q1: Out of 100 URLs, how many have each sign?
SELECT label,
       COUNT(*)                               AS urls,
       ROUND(100.0 * AVG(has_keyword), 1)     AS keyword_pct,
       ROUND(100.0 * AVG(long_code), 1)       AS long_code_pct,
       ROUND(100.0 * AVG(fake_brand), 1)      AS fake_brand_pct,
       ROUND(100.0 * AVG(sensitive_field), 1) AS sensitive_pct,
       ROUND(100.0 * AVG(has_ip), 1)          AS ip_pct
FROM fair_sample
GROUP BY label;

-- Q2: Same question, but only for URLs that have a page path
SELECT label,
       COUNT(*)                               AS urls,
       ROUND(100.0 * AVG(has_keyword), 1)     AS keyword_pct,
       ROUND(100.0 * AVG(long_code), 1)       AS long_code_pct,
       ROUND(100.0 * AVG(fake_brand), 1)      AS fake_brand_pct,
       ROUND(100.0 * AVG(sensitive_field), 1) AS sensitive_pct,
       ROUND(100.0 * AVG(has_ip), 1)          AS ip_pct
FROM fair_sample
WHERE has_path = 1
GROUP BY label;

-- Q3: Which hosting services do attackers use most?
SELECT RANK() OVER (ORDER BY COUNT(DISTINCT host) DESC) AS place,
       domain,
       COUNT(DISTINCT host) AS websites,
       COUNT(*)             AS urls
FROM all_urls
WHERE source = 'phishing_list'
  AND has_ip = 0
GROUP BY domain
ORDER BY place
LIMIT 15;



-- Q4: Which pages repeat on many different websites?
WITH pages AS (
    SELECT host,
           domain,
           LOWER(SUBSTR(url, LENGTH(host) + 1)) AS page
    FROM all_urls
    WHERE source = 'phishing_list'
      AND has_path = 1
)
SELECT SUBSTR(page, 1, INSTR(page || '?', '?') - 1) AS page_name,
       COUNT(DISTINCT host)   AS websites,
       COUNT(DISTINCT domain) AS main_domains
FROM pages
GROUP BY page_name
HAVING COUNT(DISTINCT host) >= 50
ORDER BY websites DESC
LIMIT 20;


-- Q5: Which domain endings have the most phishing?
SELECT tld,
       COUNT(*) AS urls,
       SUM(CASE WHEN label = 'phishing' THEN 1 ELSE 0 END) AS phishing,
       SUM(CASE WHEN label = 'safe' THEN 1 ELSE 0 END)     AS safe,
       ROUND(100.0 * SUM(CASE WHEN label = 'phishing' THEN 1 ELSE 0 END) / COUNT(*), 1) AS phishing_pct
FROM fair_sample
WHERE tld <> 'none'
GROUP BY tld
HAVING COUNT(*) >= 100
ORDER BY phishing_pct DESC
LIMIT 20;