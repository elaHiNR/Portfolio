"""Unit Tests for Reusable PySpark Quality & Transformation Functions.

Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

import sys
from pathlib import Path

import pytest
from pyspark.sql import SparkSession

# Ensure pipelines/src is importable during local pytest execution
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from common.quality_checks import evaluate_quality_rules, standardize_string_columns
from common.transformations import (
    build_gold_portfolio_summary,
    transform_silver_exposures,
)


@pytest.fixture(scope="session")
def spark():
    session = (
        SparkSession.builder.master("local[1]")
        .appName("databricks-platform-reference-tests")
        .getOrCreate()
    )
    yield session
    session.stop()


def test_standardize_string_columns(spark):
    df = spark.createDataFrame(
        [("  exp-01 ", "  "), ("exp-02", "Renewable Energy")],
        ["exposure_id", "sector"],
    )
    result = standardize_string_columns(df, ["exposure_id", "sector"]).collect()

    assert result[0]["exposure_id"] == "exp-01"
    assert result[0]["sector"] is None
    assert result[1]["sector"] == "Renewable Energy"


def test_evaluate_quality_rules(spark):
    df = spark.createDataFrame(
        [("EXP-1", "CP-1"), (None, "CP-2")],
        ["exposure_id", "counterparty_id"],
    )
    result = evaluate_quality_rules(df, ["exposure_id", "counterparty_id"]).collect()

    assert result[0]["_dq_passed"] is True
    assert result[1]["_dq_passed"] is False


def test_silver_and_gold_pipeline_logic(spark):
    raw_df = spark.createDataFrame(
        [
            (" exp-1 ", " cp-10 ", "Energy", " aa ", 1000000.0, 0.012),
            (" exp-2 ", " cp-10 ", "Energy", " aa ", 500000.0, 0.018),
            (" exp-3 ", " cp-20 ", "Mobility", " bbb ", 2000000.0, 0.025),
        ],
        [
            "exposure_id",
            "counterparty_id",
            "sector",
            "esg_rating",
            "exposure_amount_eur",
            "pd_score",
        ],
    )

    silver_df = transform_silver_exposures(raw_df)
    gold_df = build_gold_portfolio_summary(silver_df)
    rows = {r["sector"]: r for r in gold_df.collect()}

    assert rows["Mobility"]["total_exposure_eur"] == 2000000.0
    assert rows["Energy"]["total_exposure_eur"] == 1500000.0
    assert rows["Energy"]["counterparty_count"] == 1
    assert rows["Energy"]["facility_count"] == 2
