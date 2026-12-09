# Databricks Data & Platform Reference Architecture

**Author & Maintainer:** Dr. Helia Niroomand Rad  
**Contact:** helia.n.rad@gmail.com  
**Portfolio:** [github.com/elaHiNR/Portfolio](https://github.com/elaHiNR/Portfolio)  
**License:** MIT

---

## Overview

This repository provides a production-oriented **reference implementation and platform blueprint** for building, governing, and operating reusable data products on **Azure Databricks**.

It bridges **Data Engineering (PySpark / Spark Declarative Pipelines)**, **Infrastructure as Code (Terraform)**, **CI/CD Automation (Azure DevOps)**, **Semantic Modeling & Domain Ontologies**, and **Self-Service Consumption (Databricks Apps & Power BI / AI-BI Dashboards)**.

---

## Architecture Blueprint

```text
+-----------------------------------------------------------------------------------+
|                        CONSUMPTION & SEMANTIC LAYER                               |
|  [Power BI Semantic Models]   [Databricks AI/BI Dashboards]   [Databricks App]    |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                    SEMANTIC & GOVERNANCE LAYER (Unity Catalog)                    |
|  - Data Contracts (YAML)   - Semantic Model (YAML)   - Domain Ontology (OWL/TTL)  |
|  - Automated Quality Gates - Row/Column Security     - End-to-End Lineage         |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|               MODULAR MEDALLION PIPELINES (PySpark & Declarative DLT)             |
|   [Bronze: Raw Ingestion]  --->  [Silver: Cleansed & Validated]  --->  [Gold]     |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|              PLATFORM FOUNDATION & DELIVERY (Terraform & Azure DevOps)            |
|  - Unity Catalog, Schemas, Cluster Policies & RBAC (Terraform)                    |
|  - Automated Linting, Unit Tests, Contract Checks & Staged Rollouts (Azure YAML)  |
+-----------------------------------------------------------------------------------+
```

---

## Repository Structure

```text
databricks-platform-reference-architecture/
├── README.md                          # Architecture overview, design decisions & setup guide
├── LICENSE                            # MIT License attributed to Dr. Helia Niroomand Rad
├── .gitignore                         # Standard Python, Terraform & Databricks ignores
├── .azure-pipelines/
│   ├── ci-validate.yml                # Linting, Pytest, Data-Contract & Terraform validation
│   └── cd-deploy.yml                  # Staged deployment with environment approval gates
├── infra/
│   └── terraform/
│       ├── main.tf                    # Unity Catalog, Medallion schemas & cluster policies
│       ├── variables.tf               # Environment parameters (dev / test / prod)
│       ├── permissions.tf             # RBAC role model (Platform, Producer, Consumer)
│       └── README.md                  # Infrastructure-as-Code & permission concept
├── pipelines/
│   ├── src/
│   │   ├── common/
│   │   │   ├── __init__.py
│   │   │   ├── quality_checks.py      # Reusable PySpark data quality & standardization helpers
│   │   │   └── transformations.py     # Modular PySpark business & dimensional transformations
│   │   └── dlt_medallion/
│   │       └── credit_esg_pipeline.py # Spark Declarative / DLT pipeline (Bronze -> Silver -> Gold)
│   └── tests/
│       └── test_transformations.py    # Pytest unit tests for PySpark transformations & quality rules
├── semantics-and-contracts/
│   ├── data_contract.yaml             # Machine-readable Data Contract (schema, SLA, PII, DQ rules)
│   ├── semantic_model.yaml            # Business entities, measures, dimensions & semantic joins
│   ├── ontology.ttl                   # OWL/RDF domain ontology for financial & ESG risk concepts
│   └── validate_contracts.py          # Automated contract & semantic consistency validator for CI
└── apps-and-bi/
    ├── databricks_app/
    │   ├── app.py                     # Interactive Databricks App (Data Product & Glossary Explorer)
    │   ├── app.yaml                   # Databricks Apps runtime & permission configuration
    │   └── requirements.txt           # Minimal runtime dependencies
    └── bi_integration/
        └── powerbi_semantic_guide.md  # Integration guide for Power BI & Databricks AI/BI Dashboards
```

---

## Key Platform Standards & Design Decisions

1. **Reusable PySpark Components (`pipelines/src/common/`)**  
   Business logic and data quality rules are separated from pipeline orchestration so transformations remain testable locally via `pytest` without requiring a live cluster for unit verification.
2. **Contract-First Data Products (`semantics-and-contracts/`)**  
   Every Gold data product is backed by a `data_contract.yaml` (ownership, SLA, schema, PII classification, quality thresholds), a `semantic_model.yaml` (standardized KPIs and joins), and an `ontology.ttl` (formal domain semantics).
3. **Least-Privilege Infrastructure as Code (`infra/terraform/`)**  
   Catalogs, schemas, compute policies, and role-based access control (RBAC) are provisioned declaratively across `dev`, `test`, and `prod`.
4. **Automated Quality Gates in CI/CD (`.azure-pipelines/`)**  
   Pull requests trigger automated Python linting, `pytest` suites, `terraform validate`, and `validate_contracts.py` before deployment gates promote changes.

---

## Quickstart (Local Validation)

```bash
# 1. Create virtual environment and install test dependencies
python -m venv .venv
source .venv/bin/activate
pip install pytest pyyaml pyspark

# 2. Validate Data Contracts & Semantic Model
python semantics-and-contracts/validate_contracts.py

# 3. Run PySpark Unit Tests
pytest pipelines/tests -v
```
