-- NexaTech Retail (fictional company, synthetic data)
-- Creates the schema that holds every project object. Rerunning it starts from zero:
-- everything inside the nexatech schema is dropped. Other schemas are not touched.
DROP SCHEMA IF EXISTS nexatech CASCADE;
CREATE SCHEMA nexatech;
COMMENT ON SCHEMA nexatech IS 'NexaTech Retail sales analytics. Fictional company, synthetic data.';
