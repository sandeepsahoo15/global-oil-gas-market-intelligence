-- Step 2: load the clean CSV files.
-- Run from the repository root, after `python src/oil_data.py`:
--
--   mysql --local-infile=1 -u root -p < sql/02_load_data.sql
--
-- If MySQL says "Loading local data is disabled", run this once as an
-- administrator:  SET GLOBAL local_infile = 1;

USE oil_market;

-- The CSV repeats the country facts on every row, so it is loaded into a
-- temporary table first and then split into `country` and `energy`.
CREATE TEMPORARY TABLE staging (
    country_name VARCHAR(60), year SMALLINT, row_type VARCHAR(12), region VARCHAR(40),
    opec TINYINT, oecd TINYINT, eu TINYINT, cis TINYINT,
    oil_production_kbd DOUBLE, oil_consumption_kbd DOUBLE,
    gas_production_bcm DOUBLE, gas_consumption_bcm DOUBLE
);

-- NULLIF turns an empty cell into NULL. Without it, MySQL would store 0.
-- TRIM removes the extra line-end character that Windows adds to CSV files.
LOAD DATA LOCAL INFILE 'data/processed/oil_gas_countries.csv' INTO TABLE staging
CHARACTER SET utf8mb4 FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES
(country_name, year, row_type, region, opec, oecd, eu, cis, @op, @oc, @gp, @gc)
SET oil_production_kbd  = NULLIF(@op, ''),
    oil_consumption_kbd = NULLIF(@oc, ''),
    gas_production_bcm  = NULLIF(@gp, ''),
    gas_consumption_bcm = NULLIF(TRIM(TRAILING '\r' FROM @gc), '');

-- Emptying the tables first makes this file safe to run again.
DELETE FROM energy;
DELETE FROM country;
DELETE FROM world_totals;
DELETE FROM brent_price;

INSERT INTO country
SELECT DISTINCT country_name, row_type, region, opec, oecd, eu, cis FROM staging;

INSERT INTO energy
SELECT country_name, year, oil_production_kbd, oil_consumption_kbd, gas_production_bcm, gas_consumption_bcm
FROM staging;

LOAD DATA LOCAL INFILE 'data/processed/oil_gas_totals.csv' INTO TABLE world_totals
CHARACTER SET utf8mb4 FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES
(total_name, year, @op, @oc, @gp, @gc)
SET oil_production_kbd  = NULLIF(@op, ''),
    oil_consumption_kbd = NULLIF(@oc, ''),
    gas_production_bcm  = NULLIF(@gp, ''),
    gas_consumption_bcm = NULLIF(TRIM(TRAILING '\r' FROM @gc), '');

LOAD DATA LOCAL INFILE 'data/external/brent_annual_eia.csv' INTO TABLE brent_price
FIELDS TERMINATED BY ',' LINES TERMINATED BY '\n' IGNORE 1 LINES
(year, @price)
SET brent_usd_per_barrel = TRIM(TRAILING '\r' FROM @price);

-- Check: the countries must add up to the published world total.
-- largest_gap_pct should be 0.
SELECT ROUND(MAX(ABS(e.summed - w.oil_production_kbd) / w.oil_production_kbd) * 100, 4) AS largest_gap_pct
FROM (SELECT year, SUM(oil_production_kbd) AS summed FROM energy GROUP BY year) AS e
JOIN world_totals AS w ON w.year = e.year AND w.total_name = 'Total World';
