-- Step 5: demand, gas and prices.

USE oil_market;

-- @name: 17_consumption_growth
-- 17. Where did oil demand grow and shrink between 2015 and 2025?
SELECT e.country_name,
       ROUND(SUM(CASE WHEN e.year = 2025 THEN e.oil_consumption_kbd END) / 1000, 1) AS mbd_2025,
       ROUND((SUM(CASE WHEN e.year = 2025 THEN e.oil_consumption_kbd END)
            - SUM(CASE WHEN e.year = 2015 THEN e.oil_consumption_kbd END)) / 1000, 2) AS change_mbd
FROM energy AS e
JOIN country AS c ON c.country_name = e.country_name
WHERE c.row_type = 'country' AND e.year IN (2015, 2025)
GROUP BY e.country_name
HAVING ABS(change_mbd) >= 0.2
ORDER BY change_mbd DESC;

-- @name: 18_region_balance
-- 18. Which regions produce more oil than they use?
SELECT c.region,
       ROUND(SUM(e.oil_production_kbd) / 1000, 1) AS production_mbd,
       ROUND(SUM(e.oil_consumption_kbd) / 1000, 1) AS consumption_mbd,
       ROUND((SUM(e.oil_production_kbd) - SUM(e.oil_consumption_kbd)) / 1000, 1) AS difference_mbd
FROM energy AS e
JOIN country AS c ON c.country_name = e.country_name
WHERE e.year = 2025
GROUP BY c.region
ORDER BY difference_mbd DESC;

-- @name: 19_large_users_that_produce_little
-- 19. Which of the largest oil users produce the least of what they need?
--     A blank share means EI lists no separate production figure.
SELECT e.country_name, ROUND(e.oil_consumption_kbd / 1000, 1) AS consumption_mbd,
       ROUND(e.oil_production_kbd / e.oil_consumption_kbd * 100, 0) AS produced_at_home_pct
FROM energy AS e
JOIN country AS c ON c.country_name = e.country_name
WHERE e.year = 2025 AND c.row_type = 'country' AND e.oil_consumption_kbd >= 2000
ORDER BY produced_at_home_pct;

-- @name: 20_gas_region_share
-- 20. How has gas production moved between regions?
SELECT c.region,
       ROUND(SUM(CASE WHEN e.year = 1995 THEN e.gas_production_bcm END) / MAX(CASE WHEN e.year = 1995 THEN w.gas_production_bcm END) * 100, 1) AS share_1995,
       ROUND(SUM(CASE WHEN e.year = 2025 THEN e.gas_production_bcm END) / MAX(CASE WHEN e.year = 2025 THEN w.gas_production_bcm END) * 100, 1) AS share_2025
FROM energy AS e
JOIN country AS c ON c.country_name = e.country_name
JOIN world_totals AS w ON w.year = e.year AND w.total_name = 'Total World'
GROUP BY c.region
ORDER BY share_2025 DESC;

-- @name: 21_oil_or_gas_growth
-- 21. Has gas grown faster than oil?
SELECT CONCAT(a.year, ' to ', b.year) AS period,
       ROUND((POWER(b.oil_production_kbd / a.oil_production_kbd, 1 / 10) - 1) * 100, 1) AS oil_growth_pct_a_year,
       ROUND((POWER(b.gas_production_bcm / a.gas_production_bcm, 1 / 10) - 1) * 100, 1) AS gas_growth_pct_a_year
FROM world_totals AS a
JOIN world_totals AS b ON b.total_name = a.total_name AND b.year = a.year + 10
WHERE a.total_name = 'Total World' AND a.year IN (1975, 1985, 1995, 2005, 2015)
ORDER BY a.year;

-- @name: 22_volumes_when_prices_move
-- 22. What happened to volumes in years when the price fell or rose sharply?
--     NTILE(3) splits the years into three equal groups. This shows a link, not a cause.
WITH yearly AS (
    SELECT b.year,
           (b.brent_usd_per_barrel / LAG(b.brent_usd_per_barrel) OVER (ORDER BY b.year) - 1) * 100 AS price_change,
           (w.oil_production_kbd / LAG(w.oil_production_kbd) OVER (ORDER BY b.year) - 1) * 100 AS production_change,
           (w.oil_consumption_kbd / LAG(w.oil_consumption_kbd) OVER (ORDER BY b.year) - 1) * 100 AS consumption_change
    FROM brent_price AS b
    JOIN world_totals AS w ON w.year = b.year AND w.total_name = 'Total World'
    WHERE b.year >= 1988
), grouped AS (
    SELECT yearly.*, NTILE(3) OVER (ORDER BY price_change) AS third
    FROM yearly
    WHERE price_change IS NOT NULL
)
SELECT CASE third WHEN 1 THEN 'Price fell most' WHEN 2 THEN 'In between' ELSE 'Price rose most' END AS price_group,
       COUNT(*) AS years, ROUND(AVG(price_change), 1) AS avg_price_change_pct,
       ROUND(AVG(consumption_change), 1) AS avg_consumption_change_pct,
       ROUND(AVG(production_change), 1) AS avg_production_change_pct
FROM grouped
GROUP BY third
ORDER BY third;
