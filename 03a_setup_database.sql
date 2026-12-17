-- Week 8 | Manufacturing Line Productivity | MySQL 8.0 setup
-- Load the 4 cleaned CSVs from /cleaned_data (Workbench: right-click table > Table Data Import Wizard)
CREATE DATABASE IF NOT EXISTS mlp_week8;
USE mlp_week8;

DROP TABLE IF EXISTS fact_downtime_long; DROP TABLE IF EXISTS fact_batch;
DROP TABLE IF EXISTS dim_products;       DROP TABLE IF EXISTS dim_downtime_factors;

CREATE TABLE dim_products (
  Product VARCHAR(10) PRIMARY KEY, Flavor VARCHAR(30), Size VARCHAR(10), `Min batch time` INT);

CREATE TABLE dim_downtime_factors (
  Factor INT PRIMARY KEY, Description VARCHAR(40), `Operator Error` VARCHAR(3));

CREATE TABLE fact_batch (
  Date DATE, Product VARCHAR(10), Batch INT PRIMARY KEY, Operator VARCHAR(20),
  `Start Time` TIME, `End Time` TIME, Crosses_Midnight VARCHAR(5), Actual_Min DECIMAL(8,1),
  Flavor VARCHAR(30), Size VARCHAR(10), Min_Batch_Min INT, Excess_Min DECIMAL(8,1),
  Efficiency_Pct DECIMAL(8,3), Recorded_Downtime_Min DECIMAL(8,1), Downtime_Minus_Excess DECIMAL(8,1),
  FOREIGN KEY (Product) REFERENCES dim_products(Product));

CREATE TABLE fact_downtime_long (
  Batch INT, Factor INT, Downtime_Min DECIMAL(8,1), Factor_Description VARCHAR(40),
  Operator_Error VARCHAR(3), Date DATE, Product VARCHAR(10), Operator VARCHAR(20),
  Flavor VARCHAR(30), Size VARCHAR(10),
  PRIMARY KEY (Batch, Factor),
  FOREIGN KEY (Batch) REFERENCES fact_batch(Batch),
  FOREIGN KEY (Factor) REFERENCES dim_downtime_factors(Factor));

-- After import, expect: 6 products | 12 factors | 38 batches | 61 downtime rows
SELECT (SELECT COUNT(*) FROM dim_products) products, (SELECT COUNT(*) FROM dim_downtime_factors) factors,
       (SELECT COUNT(*) FROM fact_batch) batches, (SELECT COUNT(*) FROM fact_downtime_long) downtime_rows;
