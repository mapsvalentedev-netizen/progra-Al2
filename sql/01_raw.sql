CREATE SCHEMA IF NOT EXISTS raw;

CREATE OR REPLACE TABLE raw.billboard_hot_100_current AS
SELECT *
FROM read_csv('../data/raw/billboard-hot-100-current.csv', all_varchar = true);



