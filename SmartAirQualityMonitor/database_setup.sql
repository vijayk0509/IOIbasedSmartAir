-- Run this in SQL*Plus or SQL Developer, connected as your schema (e.g. MYDB11AM)
-- Compatible with Oracle 11g (no IDENTITY columns, uses a sequence instead)

CREATE TABLE air_quality_log (
    id            NUMBER PRIMARY KEY,
    pm25          NUMBER(10,2),
    pm10          NUMBER(10,2),
    no2           NUMBER(10,2),
    co            NUMBER(10,2),
    temperature   NUMBER(10,2),
    humidity      NUMBER(10,2),
    aqi           NUMBER(10,2),
    category      VARCHAR2(50),
    source        VARCHAR2(20),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE SEQUENCE air_quality_seq START WITH 1 INCREMENT BY 1;

-- Useful queries while testing:
-- SELECT * FROM air_quality_log ORDER BY created_at DESC;
-- SELECT source, COUNT(*) FROM air_quality_log GROUP BY source;
-- TRUNCATE TABLE air_quality_log;   -- clears all rows, keeps structure
-- DROP TABLE air_quality_log;       -- irreversible, deletes everything
-- DROP SEQUENCE air_quality_seq;
