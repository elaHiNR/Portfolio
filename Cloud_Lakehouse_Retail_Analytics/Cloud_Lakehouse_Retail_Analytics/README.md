# Cloud Lakehouse & Retail Analytics Architecture (Omnichannel & Demand Forecasting)

**Author:** Dr. Helia Niroomand Rad  
**Contact:** helia.n.rad@gmail.com  
**Portfolio:** [github.com/elaHiNR/Portfolio](https://github.com/elaHiNR/Portfolio)  
**Period:** 05/2026 – 11/2026  

---

## 1. Executive Summary & Business Use Case
This project implements an end-to-end **Cloud Lakehouse & Retail Analytics Reference Architecture** designed for omnichannel retail enterprises integrating **Point-of-Sale (POS)**, **E-Commerce**, **Inventory**, and **Product Master Data**. 

Using a **Databricks Medallion Architecture (Bronze → Silver → Gold)** and **Dimensional Data Modeling (Star Schema)**, raw multi-channel retail events are ingested, cleansed, validated via automated Data Quality Gates, and transformed into curated, AI-ready Gold Data Products supporting:
* **Omnichannel Sales & Margin Analytics**
* **Demand Forecasting & Inventory Replenishment**
* **Market Basket & Customer Cohort Analysis**

---

## 2. Architecture Overview

```text
+-------------------+     +-----------------------+     +---------------------------+     +-----------------------------+
|   Source Systems  |     |     Bronze Layer      |     |       Silver Layer        |     |         Gold Layer          |
| (Raw Ingestion)   | --> | (Immutable Raw Delta) | --> | (Cleansed & Conformed)    | --> | (Star Schema & Data Prod.)  |
+-------------------+     +-----------------------+     +---------------------------+     +-----------------------------+
| - POS Transactions|     | - bronze_pos_sales    |     | - silver_sales_unified    |     | - dim_product               |
| - E-Commerce API  |     | - bronze_ecom_orders  |     | - silver_inventory_snap   |     | - dim_store / dim_channel   |
| - ERP Inventory   |     | - bronze_inventory    |     | - silver_products_mdm     |     | - dim_date                  |
| - Product MDM     |     | - bronze_products     |     |                           |     | - fact_omnichannel_sales    |
+-------------------+     +-----------------------+     +---------------------------+     +-----------------------------+
                                                                   |                                     |
                                                                   v                                     v
                                                        [Automated DQ Gates]                  [Unity Catalog Metadata &
                                                        (Completeness, Validity,               BI / Demand Forecasting]
                                                         Uniqueness, Freshness)
```

---

## 3. Repository Structure

```text
Cloud_Lakehouse_Retail_Analytics/
├── README.md                                  # Architecture & implementation guide
├── data/
│   └── sample/
│       ├── pos_transactions_sample.csv        # Sample POS transaction feed
│       ├── ecom_orders_sample.csv             # Sample E-Commerce order feed
│       └── product_master_sample.csv          # Sample Product Master Data
├── sql/
│   ├── 01_star_schema_ddl.sql                 # Dimensional model DDL (Facts & Dimensions)
│   └── 02_retail_analytics_kpis.sql           # Omnichannel KPIs, Margin & Basket queries
└── src/
    ├── pipelines/
    │   └── medallion_elt_pipeline.py          # Bronze -> Silver -> Gold ELT pipeline
    └── quality/
        └── retail_dq_checks.py                # Automated Data Quality & Contract validation
```

---

## 4. Key Engineering & Governance Capabilities
1. **Medallion ELT Pipeline (`src/pipelines/medallion_elt_pipeline.py`):**
   * Standardizes multi-channel schemas (POS & E-Commerce), enforces currency/timestamp normalization, deduplicates transaction keys, and builds conformed Silver tables.
2. **Dimensional Modeling (`sql/01_star_schema_ddl.sql`):**
   * Implements a clean **Star Schema** (`fact_omnichannel_sales`, `dim_product`, `dim_channel`, `dim_date`) optimized for BI tools and feature engineering for demand forecasting.
3. **Automated Data Quality Gates (`src/quality/retail_dq_checks.py`):**
   * Validates **Completeness**, **Uniqueness**, **Referential Integrity**, and **Business Rule Validity** (e.g., non-negative quantities, valid discount bounds) before promoting data to Gold Data Products.
