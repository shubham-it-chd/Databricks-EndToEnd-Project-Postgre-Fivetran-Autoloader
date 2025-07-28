-- PostgreSQL SQL script generated from regions.parquet
-- Generated on: 2025-07-28 07:51:00.190795

CREATE TABLE IF NOT EXISTS regions (
    region_id TEXT,
    region TEXT
);

INSERT INTO regions (region_id, region) VALUES
('R01', 'East'),
('R02', 'West'),
('R03', 'North'),
('R04', 'South');

