-- ============================================================================
-- Cloud Lakehouse & Retail Analytics - Gold Layer Star Schema DDL (Databricks SQL)
-- Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS retail_gold
COMMENT 'Governed Gold Layer Data Products for Omnichannel Analytics & Demand Forecasting';

CREATE TABLE IF NOT EXISTS retail_gold.dim_product (
    sku_id          STRING      NOT NULL COMMENT 'Business key from Product Master Data',
    product_name    STRING      NOT NULL,
    category        STRING      NOT NULL,
    brand           STRING      NOT NULL,
    unit_cost_eur   DECIMAL(10,2) NOT NULL,
    CONSTRAINT pk_dim_product PRIMARY KEY (sku_id)
) USING DELTA;

CREATE TABLE IF NOT EXISTS retail_gold.dim_date (
    date_key        INT         NOT NULL COMMENT 'YYYYMMDD surrogate key',
    calendar_date   DATE        NOT NULL,
    year            INT         NOT NULL,
    month           INT         NOT NULL,
    day_of_week     STRING      NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key)
) USING DELTA;

CREATE TABLE IF NOT EXISTS retail_gold.fact_omnichannel_sales (
    transaction_id   STRING        NOT NULL,
    date_key         INT           NOT NULL,
    channel_id       STRING        NOT NULL COMMENT 'POS or ECOM',
    store_or_region  STRING        NOT NULL,
    sku_id           STRING        NOT NULL,
    quantity         INT           NOT NULL,
    net_revenue_eur  DECIMAL(12,2) NOT NULL,
    gross_margin_eur DECIMAL(12,2) NOT NULL,
    CONSTRAINT pk_fact_sales PRIMARY KEY (transaction_id, sku_id),
    CONSTRAINT fk_sales_product FOREIGN KEY (sku_id) REFERENCES retail_gold.dim_product(sku_id),
    CONSTRAINT fk_sales_date FOREIGN KEY (date_key) REFERENCES retail_gold.dim_date(date_key)
) USING DELTA
PARTITIONED BY (date_key);
