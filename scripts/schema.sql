-- ============================================================
-- Portico Vendor Recommender — Azure SQL Database Schema
-- Run this once against your Azure SQL database to set up tables
-- ============================================================

-- Communities
CREATE TABLE communities (
    community_id   VARCHAR(10)  PRIMARY KEY,
    community_name VARCHAR(100) NOT NULL,
    market         VARCHAR(50)  NOT NULL
);

-- Job types (HVAC, Plumbing, etc.)
CREATE TABLE job_types (
    job_type_id   VARCHAR(10)  PRIMARY KEY,
    job_type_name VARCHAR(50)  NOT NULL,
    description   VARCHAR(255)
);

-- Vendors (one row per vendor+market combination)
CREATE TABLE vendors (
    vendor_id      VARCHAR(10)  PRIMARY KEY,
    vendor_name    VARCHAR(100) NOT NULL,
    job_type_id    VARCHAR(10)  REFERENCES job_types(job_type_id),
    job_type_name  VARCHAR(50),
    market         VARCHAR(50)  NOT NULL,
    contact_email  VARCHAR(100),
    phone          VARCHAR(20),
    active         BIT          DEFAULT 1
);

-- Historical maintenance jobs
CREATE TABLE jobs (
    job_id              VARCHAR(10)    PRIMARY KEY,
    vendor_id           VARCHAR(10)    REFERENCES vendors(vendor_id),
    job_type_id         VARCHAR(10)    REFERENCES job_types(job_type_id),
    community_id        VARCHAR(10)    REFERENCES communities(community_id),
    community_name      VARCHAR(100),
    market              VARCHAR(50),
    job_date            DATE,
    resolution_days     DECIMAL(5,1),
    cost_usd            DECIMAL(10,2),
    satisfaction_score  DECIMAL(3,1),   -- 1.0 to 5.0
    callback_flag       TINYINT,         -- 1 = issue recurred
    status              VARCHAR(20)  DEFAULT 'completed'
);

-- Pre-computed vendor scores view (refreshed by the scoring job)
CREATE TABLE vendor_scores (
    score_id            INT IDENTITY PRIMARY KEY,
    vendor_id           VARCHAR(10)  REFERENCES vendors(vendor_id),
    job_type_id         VARCHAR(10),
    market              VARCHAR(50),
    composite_score     DECIMAL(6,4),
    avg_satisfaction    DECIMAL(4,2),
    avg_resolution_days DECIMAL(5,1),
    avg_cost            DECIMAL(10,2),
    callback_rate       DECIMAL(5,1),
    job_count           INT,
    computed_at         DATETIME DEFAULT GETDATE()
);

-- Index for fast recommendation lookups
CREATE INDEX idx_scores_lookup ON vendor_scores (job_type_id, market, composite_score DESC);
CREATE INDEX idx_jobs_vendor   ON jobs (vendor_id, job_type_id, market);
