-- Step 1: create the database and its tables (MySQL 8).
-- Run this first. It deletes and recreates the oil_market tables.

CREATE DATABASE IF NOT EXISTS oil_market;
USE oil_market;

DROP TABLE IF EXISTS energy;
DROP TABLE IF EXISTS world_totals;
DROP TABLE IF EXISTS brent_price;
DROP TABLE IF EXISTS country;

-- One row per country. Facts that never change live here once,
-- instead of being repeated for every year.
CREATE TABLE country (
    country_name VARCHAR(60) PRIMARY KEY,
    row_type     VARCHAR(12) NOT NULL,   -- country, other or historical (USSR)
    region       VARCHAR(40) NOT NULL,
    opec         TINYINT NOT NULL,       -- 1 = on EI's fixed OPEC list
    oecd         TINYINT NOT NULL,
    eu           TINYINT NOT NULL,
    cis          TINYINT NOT NULL
);

-- One row per country and year. NULL means "not reported", not zero.
CREATE TABLE energy (
    country_name        VARCHAR(60) NOT NULL,
    year                SMALLINT NOT NULL,
    oil_production_kbd  DOUBLE NULL,
    oil_consumption_kbd DOUBLE NULL,
    gas_production_bcm  DOUBLE NULL,
    gas_consumption_bcm DOUBLE NULL,
    PRIMARY KEY (country_name, year),
    FOREIGN KEY (country_name) REFERENCES country (country_name)
);

-- EI's published totals. Kept apart, so nobody adds them to the countries.
CREATE TABLE world_totals (
    total_name          VARCHAR(60) NOT NULL,
    year                SMALLINT NOT NULL,
    oil_production_kbd  DOUBLE NULL,
    oil_consumption_kbd DOUBLE NULL,
    gas_production_bcm  DOUBLE NULL,
    gas_consumption_bcm DOUBLE NULL,
    PRIMARY KEY (total_name, year)
);

CREATE TABLE brent_price (
    year                 SMALLINT PRIMARY KEY,
    brent_usd_per_barrel DECIMAL(7, 2) NOT NULL
);
