"""Spark Declarative / Delta Live Tables (DLT) Medallion Pipeline.

Demonstrates declarative Bronze -> Silver -> Gold tables with integrated
expectation-based data quality gates and reusable PySpark transformations.

Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

import dlt
from pyspark.sql import functions as F

from common.quality_checks import add_audit_metadata, standardize_string_columns
from common.transformations import (
    build_gold_portfolio_summary,
    transform_silver_exposures,
)


@dlt.table(
    name="bronze_credit_exposures",
    comment="Raw ingested credit and ESG exposure feed with audit metadata.",
    table_properties={"quality": "bronze"},
)
def bronze_credit_exposures():
    raw_df = spark.readStream.format("cloudFiles").option("cloudFiles.format", "json").load(
        "/Volumes/landing/credit_esg/raw_exposures/"
    )
    return add_audit_metadata(raw_df, source_system="core_risk_engine")


@dlt.table(
    name="silver_credit_exposures",
    comment="Cleansed and standardized credit exposures validated against quality expectations.",
    table_properties={"quality": "silver"},
)
@dlt.expect_or_drop("valid_exposure_id", "exposure_id IS NOT NULL")
@dlt.expect_or_drop("valid_counterparty_id", "counterparty_id IS NOT NULL")
@dlt.expect("valid_esg_rating", "esg_rating IN ('AAA', 'AA', 'A', 'BBB', 'BB', 'B', 'CCC')")
@dlt.expect("valid_pd_range", "pd_score >= 0.0 AND pd_score <= 1.0")
def silver_credit_exposures():
    bronze_df = dlt.read_stream("bronze_credit_exposures")
    cleaned_df = standardize_string_columns(
        bronze_df, ["exposure_id", "counterparty_id", "sector", "esg_rating"]
    )
    return transform_silver_exposures(cleaned_df)


@dlt.table(
    name="gold_portfolio_esg_summary",
    comment="Curated Gold data product for Power BI, Databricks AI/BI Dashboards, and Apps.",
    table_properties={"quality": "gold", "data_product": "credit_esg_portfolio_summary"},
)
def gold_portfolio_esg_summary():
    silver_df = dlt.read("silver_credit_exposures")
    return build_gold_portfolio_summary(silver_df).withColumn(
        "refreshed_at_utc", F.current_timestamp()
    )
