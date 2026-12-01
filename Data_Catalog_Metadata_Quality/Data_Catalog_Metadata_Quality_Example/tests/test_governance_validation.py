"""Unit tests for governance metadata validation.

Author: Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

import unittest
from pathlib import Path
from scripts.validate_governance_metadata import parse_simple_yaml, validate_metadata


class TestGovernanceMetadataValidation(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]

    def test_retail_example_passes(self):
        raw = (self.root / "examples/retail_assortment_product.yaml").read_text(encoding="utf-8")
        doc = parse_simple_yaml(raw)
        errors = validate_metadata(doc)
        self.assertEqual(errors, [])

    def test_customer_pii_example_passes(self):
        raw = (self.root / "examples/customer_order_analytics.yaml").read_text(encoding="utf-8")
        doc = parse_simple_yaml(raw)
        errors = validate_metadata(doc)
        self.assertEqual(errors, [])

    def test_pii_without_lawful_basis_fails(self):
        doc = {
            "data_product_id": "test.pii.missing_basis",
            "name": "Test PII Product",
            "domain": "Customer",
            "owner": {"role": "Owner", "team": "Team A"},
            "steward": {"team": "Steward A"},
            "classification": {"sensitivity_level": "CONFIDENTIAL", "validated": True},
            "gdpr_pii": {
                "contains_pii": True,
                "ropa_tracked": True,
                "lawful_basis": "NOT_APPLICABLE",
                "pii_fields": [],
            },
            "data_quality_rules": [
                {"rule_id": "DQ-1", "dimension": "COMPLETENESS", "target_field": "id", "min_pass_rate": 0.99}
            ],
        }
        errors = validate_metadata(doc)
        self.assertTrue(any("lawful_basis" in e for e in errors))
        self.assertTrue(any("pii_fields" in e for e in errors))

    def test_freshness_rule_requires_max_age(self):
        doc = {
            "data_product_id": "test.freshness.missing_age",
            "name": "Freshness Test",
            "domain": "Retail",
            "owner": {"role": "Owner", "team": "Team B"},
            "steward": {"team": "Steward B"},
            "classification": {"sensitivity_level": "INTERNAL", "validated": True},
            "gdpr_pii": {"contains_pii": False, "ropa_tracked": True, "lawful_basis": "NOT_APPLICABLE", "pii_fields": []},
            "data_quality_rules": [
                {"rule_id": "DQ-F1", "dimension": "FRESHNESS", "target_field": "ts", "min_pass_rate": 0.99}
            ],
        }
        errors = validate_metadata(doc)
        self.assertTrue(any("max_age_hours" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
