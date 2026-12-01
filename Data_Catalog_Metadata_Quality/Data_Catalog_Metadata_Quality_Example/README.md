# Data Catalog, Metadata & Data Quality Governance Example

Author: Helia Niroomand Rad (`helia.n.rad@gmail.com`)

A compact, practical reference example demonstrating how to structure:
- **Data Catalog & Business Metadata** (domain ownership, glossary terms, lineage, retention/lifecycle)
- **GDPR / PII & Classification Metadata** (sensitivity tier, PII fields, lawful basis, RoPA alignment)
- **Data Quality Rules & Thresholds** (completeness, validity/plausibility, freshness, escalation path)

Designed to complement Data Governance Principal & AI/Data Governance portfolios (`github.com/elaHiNR`).

## Repository Structure

```text
Data_Catalog_Metadata_Quality_Example/
├── README.md
├── schemas/
│   └── data_product_governance_schema.json
├── examples/
│   ├── retail_assortment_product.yaml
│   └── customer_order_analytics.yaml
├── scripts/
│   └── validate_governance_metadata.py
└── tests/
    └── test_governance_validation.py
```

## Quick Start (Python Standard Library)

Run the metadata and data quality rule validator:

```bash
python3 scripts/validate_governance_metadata.py examples/retail_assortment_product.yaml
```

Run unit tests:

```bash
python3 -m unittest discover -s tests -v
```
