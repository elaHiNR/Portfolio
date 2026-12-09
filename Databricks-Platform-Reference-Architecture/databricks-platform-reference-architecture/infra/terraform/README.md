# Infrastructure as Code (Terraform)

**Author:** Dr. Helia Niroomand Rad (`helia.n.rad@gmail.com`)

## Purpose

This module defines the reproducible Unity Catalog layout, compute policies, and role-based access control (RBAC) for a domain data product on Azure Databricks.

## Governance & Security Principles

- **Environment Isolation:** Separate catalogs (`dev_`, `test_`, `prod_`) prevent accidental cross-environment writes.
- **Least Privilege:** Consumers only receive `USE_CATALOG`, `USE_SCHEMA`, and `SELECT` on the curated `gold` layer; raw `bronze` and `silver` layers remain restricted to data producers and platform engineers.
- **Cost & Operational Guardrails:** Cluster policies enforce auto-termination and mandatory domain/environment tags for FinOps chargeback.
