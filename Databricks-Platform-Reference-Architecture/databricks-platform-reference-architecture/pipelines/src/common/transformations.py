"""Modular PySpark Business Transformations for Credit & ESG Data Products.

Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def transform_silver_exposures(raw_df: DataFrame) -> DataFrame:
    """Cleanse and type-cast raw exposure records for the Silver layer."""
    return (
        raw_df.withColumn("exposure_id", F.upper(F.trim(F.col("exposure_id"))))
        .withColumn("counterparty_id", F.upper(F.trim(F.col("counterparty_id"))))
        .withColumn("esg_rating", F.upper(F.trim(F.col("esg_rating"))))
        .withColumn("exposure_amount_eur", F.col("exposure_amount_eur").cast("double"))
        .withColumn("pd_score", F.col("pd_score").cast("double"))
        .filter(F.col("exposure_amount_eur") >= 0.0)
    )


def build_gold_portfolio_summary(silver_df: DataFrame) -> DataFrame:
    """Aggregate Silver exposures into a curated Gold semantic KPI table."""
    return (
        silver_df.groupBy("sector", "esg_rating")
        .agg(
            F.countDistinct("counterparty_id").alias("counterparty_count"),
            F.count("exposure_id").alias("facility_count"),
            F.round(F.sum("exposure_amount_eur"), 2).alias("total_exposure_eur"),
            F.round(F.avg("pd_score"), 4).alias("avg_probability_of_default"),
        )
        .orderBy(F.col("total_exposure_eur").desc())
    )
