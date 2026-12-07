"""
Automated Data Quality Gates for Retail Lakehouse Data Products
Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

from dataclasses import dataclass
import pandas as pd


@dataclass
class DQRuleResult:
    rule_name: str
    dimension: str
    passed: bool
    failed_records: int
    details: str


def run_retail_dq_suite(fact_sales: pd.DataFrame, dim_product: pd.DataFrame) -> list[DQRuleResult]:
    """Executes automated completeness, uniqueness, referential integrity, and validity checks."""
    results: list[DQRuleResult] = []

    # 1. Completeness: No nulls in primary business keys
    null_keys = int(fact_sales[["transaction_id", "sku_id", "date_key"]].isna().any(axis=1).sum())
    results.append(DQRuleResult(
        rule_name="pk_not_null",
        dimension="Completeness",
        passed=null_keys == 0,
        failed_records=null_keys,
        details="Primary/foreign keys must not contain NULL values."
    ))

    # 2. Uniqueness: Composite grain (transaction_id, sku_id) must be unique
    dup_grain = int(fact_sales.duplicated(subset=["transaction_id", "sku_id"]).sum())
    results.append(DQRuleResult(
        rule_name="unique_transaction_line",
        dimension="Uniqueness",
        passed=dup_grain == 0,
        failed_records=dup_grain,
        details="Duplicate (transaction_id, sku_id) grain detected."
    ))

    # 3. Referential Integrity: All SKUs exist in dim_product
    valid_skus = set(dim_product["sku_id"].unique())
    orphan_skus = int((~fact_sales["sku_id"].isin(valid_skus)).sum())
    results.append(DQRuleResult(
        rule_name="ri_sku_exists_in_dim_product",
        dimension="Referential Integrity",
        passed=orphan_skus == 0,
        failed_records=orphan_skus,
        details="Every sold SKU must map to governed Product Master Data."
    ))

    # 4. Validity: Quantity > 0 and net revenue >= 0
    invalid_metrics = int(((fact_sales["quantity"] <= 0) | (fact_sales["net_revenue_eur"] < 0)).sum())
    results.append(DQRuleResult(
        rule_name="positive_quantity_and_revenue",
        dimension="Validity",
        passed=invalid_metrics == 0,
        failed_records=invalid_metrics,
        details="Quantities must be positive and net revenue non-negative."
    ))

    return results
