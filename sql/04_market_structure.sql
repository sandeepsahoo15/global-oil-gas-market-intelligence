-- Step 4: how the market is built, and how steady it is.
-- Volumes are divided by 1,000 to show million barrels a day (mb/d).

USE oil_market;

-- @name: 08_world_by_decade
-- 8. How large was the market at the start of each decade, and today?
SELECT year,
       ROUND(oil_production_kbd / 1000, 1) AS oil_production_mbd,
       ROUND(oil_consumption_kbd / 1000, 1) AS oil_consumption_mbd,
       ROUND(gas_production_bcm, 0) AS gas_production_bcm
FROM world_totals
WHERE total_name = 'Total World' AND year IN (1970, 1980, 1990, 2000, 2010, 2020, 2025)
ORDER BY year;

-- @name: 09_yearly_growth
-- 9. How fast did world production grow each year, and what is the trend?
--    The moving average takes this year and the two before it.
WITH yearly AS (
    SELECT year, oil_production_kbd / 1000 AS mbd,
           (oil_production_kbd / LAG(oil_production_kbd) OVER (ORDER BY year) - 1) * 100 AS growth
    FROM world_totals
    WHERE total_name = 'Total World'
)
SELECT year, ROUND(mbd, 1) AS mbd, ROUND(growth, 1) AS growth_pct,
       ROUND(AVG(growth) OVER (ORDER BY year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS three_year_avg_pct
FROM yearly
WHERE growth IS NOT NULL
ORDER BY year;

-- @name: 10_largest_falls
-- 10. In which years did world production fall the most?
WITH yearly AS (
    SELECT year, oil_production_kbd / 1000 AS mbd,
           LAG(oil_production_kbd) OVER (ORDER BY year) / 1000 AS mbd_before
    FROM world_totals
    WHERE total_name = 'Total World'
)
SELECT year, ROUND(mbd - mbd_before, 1) AS change_mbd, ROUND((mbd / mbd_before - 1) * 100, 1) AS change_pct
FROM yearly
WHERE mbd < mbd_before
ORDER BY change_mbd
LIMIT 5;

-- @name: 11_concentration
-- 11. Is production getting more concentrated in a few countries?
--     The Herfindahl index (HHI) adds up the squared market shares. It would be
--     10,000 with a single producer, and it is close to 0 with many small ones.
--     It uses single countries only, so the grouped "Other" rows are left out.
WITH ranked AS (
    SELECT e.year, c.row_type, e.oil_production_kbd / SUM(e.oil_production_kbd) OVER (PARTITION BY e.year) * 100 AS share_pct,
           ROW_NUMBER() OVER (PARTITION BY e.year ORDER BY c.row_type <> 'country', e.oil_production_kbd DESC) AS position
    FROM energy AS e
    JOIN country AS c ON c.country_name = e.country_name
    WHERE e.year IN (1985, 1995, 2005, 2015, 2025) AND e.oil_production_kbd IS NOT NULL
)
SELECT year,
       ROUND(SUM(CASE WHEN position <= 3 THEN share_pct END), 1) AS top_3_share,
       ROUND(SUM(CASE WHEN position <= 10 THEN share_pct END), 1) AS top_10_share,
       ROUND(SUM(CASE WHEN row_type = 'country' THEN share_pct * share_pct END), 0) AS hhi
FROM ranked
GROUP BY year
ORDER BY year;

-- @name: 12_countries_for_80_percent
-- 12. How many countries does it take to reach 80% of world production?
--     The running total adds each country to all the larger ones before it.
WITH shares AS (
    SELECT e.country_name, c.row_type,
           e.oil_production_kbd / SUM(e.oil_production_kbd) OVER () * 100 AS share_pct
    FROM energy AS e
    JOIN country AS c ON c.country_name = e.country_name
    WHERE e.year = 2025 AND e.oil_production_kbd IS NOT NULL
), running AS (
    SELECT country_name, share_pct,
           ROW_NUMBER() OVER (ORDER BY share_pct DESC) AS position,
           SUM(share_pct) OVER (ORDER BY share_pct DESC) AS running_pct
    FROM shares
    WHERE row_type = 'country'
)
SELECT position, country_name, ROUND(share_pct, 1) AS share_pct, ROUND(running_pct, 1) AS running_pct
FROM running
WHERE running_pct - share_pct < 80
ORDER BY position;

-- @name: 13_rank_changes
-- 13. How did today's ten largest producers rank twenty years ago?
WITH ranked AS (
    SELECT e.year, e.country_name, RANK() OVER (PARTITION BY e.year ORDER BY e.oil_production_kbd DESC) AS position
    FROM energy AS e
    JOIN country AS c ON c.country_name = e.country_name
    WHERE c.row_type = 'country' AND e.year IN (2005, 2025) AND e.oil_production_kbd IS NOT NULL
)
SELECT n.country_name, o.position AS rank_2005, n.position AS rank_2025,
       CAST(o.position AS SIGNED) - CAST(n.position AS SIGNED) AS places_gained
FROM ranked AS n
JOIN ranked AS o ON o.country_name = n.country_name AND o.year = 2005
WHERE n.year = 2025 AND n.position <= 10
ORDER BY rank_2025;

-- @name: 14_growth_streaks
-- 14. Which countries have grown every year for the longest time, up to 2025?
--     last_break is the latest year in which output did not grow. Every year
--     after it was a year of growth.
WITH yearly AS (
    SELECT e.country_name, e.year, e.oil_production_kbd AS kbd,
           LAG(e.oil_production_kbd) OVER (PARTITION BY e.country_name ORDER BY e.year) AS kbd_before
    FROM energy AS e
    JOIN country AS c ON c.country_name = e.country_name
    WHERE c.row_type = 'country' AND e.oil_production_kbd IS NOT NULL
), breaks AS (
    SELECT country_name,
           MAX(CASE WHEN kbd_before IS NULL OR kbd <= kbd_before THEN year END) AS last_break,
           MAX(CASE WHEN year = 2025 THEN kbd END) AS kbd_2025
    FROM yearly
    GROUP BY country_name
)
SELECT country_name, 2025 - last_break AS years_of_growth, ROUND(kbd_2025 / 1000, 1) AS mbd_2025
FROM breaks
WHERE kbd_2025 >= 500 AND last_break < 2025
ORDER BY years_of_growth DESC, mbd_2025 DESC
LIMIT 10;

-- @name: 15_steadiness
-- 15. Which large producers are the steadiest, and which swing the most?
--     The standard deviation shows how far a typical year is from the average.
WITH yearly AS (
    SELECT e.country_name, e.year, e.oil_production_kbd AS kbd,
           (e.oil_production_kbd / LAG(e.oil_production_kbd) OVER (PARTITION BY e.country_name ORDER BY e.year) - 1) * 100 AS growth
    FROM energy AS e
    JOIN country AS c ON c.country_name = e.country_name
    WHERE c.row_type = 'country' AND e.year >= 2004
)
SELECT country_name, ROUND(AVG(growth), 1) AS average_growth_pct, ROUND(STDDEV_SAMP(growth), 1) AS swing_pct,
       ROUND(MIN(growth), 1) AS worst_year_pct
FROM yearly
WHERE year >= 2005
GROUP BY country_name
HAVING MAX(CASE WHEN year = 2025 THEN kbd END) >= 1000
ORDER BY swing_pct DESC;

-- @name: 16_opec_and_others_by_decade
-- 16. Did growth come from EI's OPEC group or from everyone else?
WITH groups_by_year AS (
    SELECT e.year,
           SUM(CASE WHEN c.opec = 1 THEN e.oil_production_kbd END) / 1000 AS opec_mbd,
           SUM(CASE WHEN c.opec = 0 THEN e.oil_production_kbd END) / 1000 AS others_mbd
    FROM energy AS e
    JOIN country AS c ON c.country_name = e.country_name
    WHERE e.year IN (1965, 1975, 1985, 1995, 2005, 2015, 2025)
    GROUP BY e.year
), changes AS (
    SELECT year, opec_mbd - LAG(opec_mbd) OVER (ORDER BY year) AS opec_change,
           others_mbd - LAG(others_mbd) OVER (ORDER BY year) AS others_change
    FROM groups_by_year
)
SELECT CONCAT(year - 10, ' to ', year) AS period, ROUND(opec_change, 1) AS opec_change_mbd, ROUND(others_change, 1) AS others_change_mbd
FROM changes
WHERE opec_change IS NOT NULL
ORDER BY year;
