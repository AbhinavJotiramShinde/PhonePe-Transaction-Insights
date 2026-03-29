CREATE DATABASE IF NOT EXISTS phonepe;
USE phonepe;
CREATE TABLE IF NOT EXISTS aggregated_transaction (
    id INT AUTO_INCREMENT PRIMARY KEY,
    state VARCHAR(100),
    year INT,
    quarter INT,
    transaction_name VARCHAR(150),
    transaction_type VARCHAR(50),
    transaction_count BIGINT,
    transaction_amount DOUBLE
);
CREATE TABLE IF NOT EXISTS aggregated_insurance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    state VARCHAR(100),
    year INT,
    quarter INT,
    insurance_name VARCHAR(150),
    insurance_type VARCHAR(50),
    insurance_count BIGINT,
    insurance_amount DOUBLE
);
CREATE TABLE IF NOT EXISTS aggregated_user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    state VARCHAR(100),
    year INT,
    quarter INT,
    registered_users BIGINT,
    app_opens BIGINT,
    brand VARCHAR(100),
    brand_count BIGINT,
    brand_percentage DOUBLE
);
CREATE TABLE IF NOT EXISTS map_transaction_hover (
    id INT AUTO_INCREMENT PRIMARY KEY,
    year INT,
    quarter INT,
    state VARCHAR(100),
    transaction_type VARCHAR(50),
    transaction_count BIGINT,
    transaction_amount DOUBLE
);
CREATE TABLE IF NOT EXISTS map_insurance_hover (
    id INT AUTO_INCREMENT PRIMARY KEY,
    year INT,
    quarter INT,
    state VARCHAR(100),
    insurance_type VARCHAR(50),
    insurance_count BIGINT,
    insurance_amount DOUBLE
);
CREATE TABLE IF NOT EXISTS map_user_hover (
    id INT AUTO_INCREMENT PRIMARY KEY,
    year INT,
    quarter INT,
    state VARCHAR(100),
    registered_users BIGINT,
    app_opens BIGINT
);
CREATE TABLE IF NOT EXISTS top_transaction (
    id INT AUTO_INCREMENT PRIMARY KEY,
    year INT,
    quarter INT,
    ranking_level VARCHAR(20),
    entity_name VARCHAR(150),
    transaction_type VARCHAR(50),
    transaction_count BIGINT,
    transaction_amount DOUBLE
);
CREATE TABLE IF NOT EXISTS top_insurance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    year INT,
    quarter INT,
    ranking_level VARCHAR(20),
    entity_name VARCHAR(150),
    insurance_type VARCHAR(50),
    insurance_count BIGINT,
    insurance_amount DOUBLE
);
CREATE TABLE IF NOT EXISTS top_user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    year INT,
    quarter INT,
    ranking_level VARCHAR(20),
    entity_name VARCHAR(150),
    registered_users BIGINT
);
SELECT 
    year,
    SUM(transaction_count) AS total_transaction_count,
    SUM(transaction_amount) AS total_transaction_amount
FROM aggregated_transaction
GROUP BY year
ORDER BY year;

SELECT 
    year,
    quarter,
    SUM(transaction_count) AS total_transaction_count,
    SUM(transaction_amount) AS total_transaction_amount
FROM aggregated_transaction
GROUP BY year, quarter
ORDER BY year, quarter;

SELECT 
    transaction_name,
    SUM(transaction_count) AS total_transaction_count,
    SUM(transaction_amount) AS total_transaction_amount
FROM aggregated_transaction
GROUP BY transaction_name
ORDER BY total_transaction_amount DESC;

SELECT 
    state,
    SUM(transaction_count) AS total_transaction_count,
    SUM(transaction_amount) AS total_transaction_amount
FROM aggregated_transaction
GROUP BY state
ORDER BY total_transaction_amount DESC;

SELECT 
    brand,
    SUM(brand_count) AS total_brand_users,
    AVG(brand_percentage) AS avg_brand_share
FROM aggregated_user
WHERE brand IS NOT NULL
GROUP BY brand
ORDER BY total_brand_users DESC;

SELECT 
    brand,
    SUM(brand_count) AS total_brand_users,
    AVG(brand_percentage) AS avg_brand_share
FROM aggregated_user
WHERE brand IS NOT NULL
GROUP BY brand
ORDER BY total_brand_users DESC;

SELECT 
    year,
    SUM(insurance_count) AS total_insurance_transactions,
    SUM(insurance_amount) AS total_insurance_amount
FROM aggregated_insurance
GROUP BY year
ORDER BY year;

SELECT 
    year,
    SUM(insurance_count) AS total_insurance_transactions,
    SUM(insurance_amount) AS total_insurance_amount
FROM aggregated_insurance
GROUP BY year
ORDER BY year;

SELECT 
    year,
    quarter,
    SUM(insurance_count) AS total_insurance_transactions,
    SUM(insurance_amount) AS total_insurance_amount
FROM aggregated_insurance
GROUP BY year, quarter
ORDER BY year, quarter;

SELECT 
    state,
    SUM(insurance_count) AS total_insurance_transactions,
    SUM(insurance_amount) AS total_insurance_amount
FROM aggregated_insurance
GROUP BY state
ORDER BY total_insurance_amount DESC;

SELECT 
    state,
    SUM(transaction_amount) AS total_transaction_amount
FROM aggregated_transaction
GROUP BY state
ORDER BY total_transaction_amount DESC
LIMIT 10;

SELECT 
    state,
    SUM(transaction_amount) AS total_transaction_amount
FROM aggregated_transaction
GROUP BY state
ORDER BY total_transaction_amount ASC
LIMIT 10;

SELECT 
    entity_name AS district,
    SUM(transaction_amount) AS total_transaction_amount
FROM top_transaction
WHERE ranking_level = 'district'
  AND year = 2024
  AND quarter = 1
GROUP BY entity_name
ORDER BY total_transaction_amount DESC
LIMIT 10;

SELECT 
    entity_name AS district,
    SUM(transaction_amount) AS total_transaction_amount
FROM top_transaction
WHERE ranking_level = 'district'
  AND year = 2024
  AND quarter = 1
GROUP BY entity_name
ORDER BY total_transaction_amount DESC

SELECT 
    year,
    SUM(registered_users) AS total_registered_users,
    SUM(app_opens) AS total_app_opens
FROM map_user_hover
GROUP BY year
ORDER BY year;

SELECT 
    year,
    SUM(registered_users) AS total_registered_users,
    SUM(app_opens) AS total_app_opens
FROM map_user_hover
GROUP BY year
ORDER BY year;

SELECT 
    entity_name AS district,
    SUM(registered_users) AS total_registered_users
FROM top_user
WHERE ranking_level = 'district'
  AND year = 2024
  AND quarter = 1
GROUP BY entity_name
ORDER BY total_registered_users DESC
LIMIT 10;