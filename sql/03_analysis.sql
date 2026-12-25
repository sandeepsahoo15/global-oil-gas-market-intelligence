-- Step 3: answer the market questions with SQL.
-- Volumes are divided by 1,000 to show million barrels a day (mb/d).

USE oil_market;

-- @name: 01_top_producers
-- 1. Who are the ten largest oil producers in 2025, and what is their share?
--    New idea: a window function. SUM(...) OVER () adds up all rows without
--    collapsing them into one, so each row can be compared with the total.
WITH shares AS (
    SELECT e.country_name, c.row_type, e.oil_production_kbd,
           e.oil_production_kbd / SUM(e.oil_production_kbd) OVER () * 100 AS share_pct
    FROM energy AS e
    JOIN country AS c ON c.country_name = e.country_name
    WHERE e.year = 2025
)
SELECT RANK() OVER (ORDER BY oil_production_kbd DESC) AS position,
       country_name,
       ROUND(oil_production_kbd / 1000, 1) AS mbd,
       ROUND(share_pct, 1) AS share_pct
FROM shares
WHERE row_type = 'country' AND oil_production_kbd IS NOT NULL
ORDER BY position
LIMIT 10;

-- @name: 02_growth_2015_2025
-- 2. Which countries added or lost the most between 2015 and 2025?
--    COALESCE counts "not reported" as zero, because countries such as Guyana
--    started producing after 2015.
SELECT e.country_name,
       ROUND((COALESCE(SUM(CASE WHEN e.year = 2025 THEN e.oil_production_kbd END), 0)
            - COALESCE(SUM(CASE WHEN e.year = 2015 THEN e.oil_production_kbd END), 0)) / 1000, 2) AS change_mbd
FROM energy AS e
JOIN country AS c ON c.country_name = e.country_name
WHERE c.row_type = 'country' AND e.year IN (2015, 2025)
GROUP BY e.country_name
HAVING change_mbd <> 0
ORDER BY change_mbd DESC;

-- @name: 03_region_share
-- 3. How has each region's share of world production changed?
SELECT c.region,
       ROUND(SUM(CASE WHEN e.year = 1965 THEN e.oil_production_kbd END) / MAX(CASE WHEN e.year = 1965 THEN w.oil_production_kbd END) * 100, 1) AS share_1965,
       ROUND(SUM(CASE WHEN e.year = 1995 THEN e.oil_production_kbd END) / MAX(CASE WHEN e.year = 1995 THEN w.oil_production_kbd END) * 100, 1) AS share_1995,
       ROUND(SUM(CASE WHEN e.year = 2025 THEN e.oil_production_kbd END) / MAX(CASE WHEN e.year = 2025 THEN w.oil_production_kbd END) * 100, 1) AS share_2025
FROM energy AS e
JOIN country AS c ON c.country_name = e.country_name
JOIN world_totals AS w ON w.year = e.year AND w.total_name = 'Total World'
GROUP BY c.region
ORDER BY share_2025 DESC;

-- @name: 04_opec_share
-- 4. How has the share of EI's OPEC group changed?
--    The list of members is fixed, so this is not the membership of each year.
SELECT e.year,
       ROUND(SUM(CASE WHEN c.opec = 1 THEN e.oil_production_kbd END) / SUM(e.oil_production_kbd) * 100, 1) AS opec_share_pct
FROM energy AS e
JOIN country AS c ON c.country_name = e.country_name
WHERE e.year IN (1965, 1973, 1985, 1995, 2005, 2015, 2025)
GROUP BY e.year
ORDER BY e.year;

-- @name: 05_supply_demand_ratio
-- 5. Who produced more oil than they used in 2025?
--    Supply-demand ratio = production / consumption. Above 1 means more
--    produced than used. It is a hint about trade, not a trade figure.
SELECT e.country_name,
       ROUND(e.oil_production_kbd / 1000, 1) AS production_mbd,
       ROUND(e.oil_consumption_kbd / 1000, 1) AS consumption_mbd,
       ROUND(e.oil_production_kbd / e.oil_consumption_kbd, 2) AS supply_demand_ratio
FROM energy AS e
JOIN country AS c ON c.country_name = e.country_name
WHERE e.year = 2025 AND c.row_type = 'country'
  AND e.oil_production_kbd >= 1000 AND e.oil_consumption_kbd IS NOT NULL
ORDER BY supply_demand_ratio DESC;

-- @name: 06_below_peak
-- 6. Which large producers are furthest below their best year?
--    ROW_NUMBER() numbers each country's years from highest output to lowest,
--    so number 1 is the peak.
WITH ranked AS (
    SELECT country_name, year, oil_production_kbd,
           ROW_NUMBER() OVER (PARTITION BY country_name ORDER BY oil_production_kbd DESC) AS place
    FROM energy
    WHERE oil_production_kbd IS NOT NULL
)
SELECT p.country_name,
       p.year AS peak_year,
       ROUND(p.oil_production_kbd / 1000, 1) AS peak_mbd,
       ROUND(n.oil_production_kbd / 1000, 1) AS mbd_2025,
       ROUND(n.oil_production_kbd / p.oil_production_kbd * 100, 0) AS pct_of_peak
FROM ranked AS p
JOIN country AS c ON c.country_name = p.country_name AND c.row_type = 'country'
JOIN energy AS n ON n.country_name = p.country_name AND n.year = 2025
WHERE p.place = 1 AND p.oil_production_kbd >= 1000 AND n.oil_production_kbd IS NOT NULL
ORDER BY pct_of_peak
LIMIT 10;

-- @name: 07_price_and_production
-- 7. How did world production and the Brent price change each year?
--    LAG() reads the value from the year before.
WITH yearly AS (
    SELECT b.year, b.brent_usd_per_barrel AS brent, w.oil_production_kbd AS production,
           LAG(b.brent_usd_per_barrel) OVER (ORDER BY b.year) AS brent_before,
           LAG(w.oil_production_kbd) OVER (ORDER BY b.year) AS production_before
    FROM brent_price AS b
    JOIN world_totals AS w ON w.year = b.year AND w.total_name = 'Total World'
    WHERE b.year >= 1988   -- the 1987 price covers only part of the year
)
SELECT year, brent,
       ROUND((brent / brent_before - 1) * 100, 1) AS brent_change_pct,
       ROUND((production / production_before - 1) * 100, 1) AS production_change_pct
FROM yearly
WHERE brent_before IS NOT NULL
ORDER BY year;

-- Your turn
-- 1. Change query 1 to show the ten largest oil CONSUMERS in 2025.
-- 2. Change query 2 to compare 2005 with 2015. Which country led that decade?
-- 3. Write a query that shows the ten largest gas producers and their share of
--    the world. Hint: start from query 1.
