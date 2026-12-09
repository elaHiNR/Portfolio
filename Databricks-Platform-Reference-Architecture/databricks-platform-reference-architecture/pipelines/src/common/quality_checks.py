"""Reusable PySpark Data Quality & Standardization Helpers.

Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def standardize_string_columns(df: DataFrame, columns: list[str]) -> DataFrame:
    """Trim whitespace and normalize empty strings to null."""
    result = df
    for col_name in columns:
        if col_name in result.columns:
            trimmed = F.trim(F.col(col_name))
            result = result.withColumn(
                col_name,
                F.when(trimmed == "", F.lit(None)).otherwise(trimmed),
            )
    return result


def add_audit_metadata(df: DataFrame, source_system: str) -> DataFrame:
    """Attach standardized ingestion metadata columns for lineage and auditability."""
    return df.withColumn("_source_system", F.lit(source_system)).withColumn(
        "_ingested_at_utc", F.current_timestamp()
    )


def evaluate_quality_rules(df: DataFrame, non_null_cols: list[str]) -> DataFrame:
    """Flag records failing mandatory non-null quality gates without silent drops."""
    conditions = [F.col(c).isNotNull() for c in non_null_cols if c in df.columns]
    if not conditions:
        return df.withColumn("_dq_passed", F.lit(True))

    combined_rule = conditions[0]
    for cond in conditions[1:]:
        combined_rule = combined_rule & cond

    return df.withColumn("_dq_passed", F.coalesce(combined_rule, F.lit(False)))
