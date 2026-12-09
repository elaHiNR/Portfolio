# Power BI & Databricks AI/BI Dashboard Integration Guide

**Author:** Dr. Helia Niroomand Rad (`helia.n.rad@gmail.com`)

---

## 1. Consumption Architecture

Curated Gold tables in Unity Catalog (`prod_credit_esg_dp.gold.gold_portfolio_esg_summary`) serve as the single source of truth for both **Power BI** and **Databricks AI/BI Dashboards**:

1. **Connectivity:** Power BI connects via the native **Azure Databricks Connector** (using Entra ID / OAuth SSO and a dedicated Databricks SQL Warehouse).
2. **Storage Mode:**
   - **DirectQuery** for near-real-time governance and large datasets where Unity Catalog Row-Level Security (RLS) and Column Masks must be enforced dynamically per user identity.
   - **Import / Composite Mode** for executive summary dashboards requiring sub-second visual interactions.
3. **Semantic Alignment:** Measure definitions (`TotalCreditExposureEUR`, `WeightedAveragePD`, `ActiveCounterparties`) and dimension hierarchies in Power BI mirror `semantics-and-contracts/semantic_model.yaml` so KPIs remain consistent across Power BI, Databricks AI/BI Dashboards, and Databricks Apps.

---

## 2. Governance & Deployment Checklist

- [ ] Consumer group (`grp_credit_esg_consumers`) granted `USE_CATALOG`, `USE_SCHEMA`, and `SELECT` on `gold` only.
- [ ] Data Contract SLA and freshness checks verified in CI/CD before workspace promotion.
- [ ] Semantic KPI definitions documented and linked to `ontology.ttl`.
