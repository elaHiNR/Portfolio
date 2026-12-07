"""
Unit tests for Retail Lakehouse Medallion ELT pipeline and Data Quality checks.
Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

from src.pipelines.medallion_elt_pipeline import RetailLakehouseELT
from src.quality.retail_dq_checks import run_retail_dq_suite


def test_medallion_elt_and_dq_suite():
    elt = RetailLakehouseELT(base_path=".")
    bronze = elt.ingest_bronze()
    silver = elt.transform_silver(bronze)
    gold = elt.build_gold_star_schema(silver)

    assert len(gold["fact_omnichannel_sales"]) > 0
    assert len(gold["dim_product"]) > 0
    assert len(gold["dim_date"]) > 0

    dq_results = run_retail_dq_suite(gold["fact_omnichannel_sales"], gold["dim_product"])
    assert len(dq_results) == 4
    assert all(r.passed for r in dq_results), f"DQ check failed: {dq_results}"
