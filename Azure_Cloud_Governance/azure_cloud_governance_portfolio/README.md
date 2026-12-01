# Azure Cloud Architecture & Shift-Left AI Governance Blueprint

Author: Helia Niroomand Rad (`helia.n.rad@gmail.com`)


Dieses Portfolio-Projekt zeigt eine Referenzarchitektur auf **Microsoft Azure** für regulierte Daten- und KI-Plattformen (orientiert an **EU AI Act**, **DSGVO**, **ISO/IEC 42001** und **Zero-Trust / Least-Privilege**).

## Architektur-Überblick
- **Landing Zone & Netzwerk:** Segmentierte VNets, Private Endpoints, NSGs und Azure Front Door / API Management für kontrollierten Zugriff.
- **Zonen- & Governance-Modell:** Trennung von *Landing/Raw*, *Curated/Analytics* und *AI/ML Sandboxes* mit **Microsoft Purview** (Data Catalog, Lineage, Sensitivity/Information Classification) und **Azure RBAC**.
- **Policy-as-Code & Shift-Left Compliance:** Infrastruktur- und Release-Checks (Azure Policy + OPA/Rego) bereits vor dem Deployment in CI/CD-Pipelines.

## Dateien im Ordner
- `architecture.md` – Detaillierte Architekturbeschreibung, Datenflüsse und Kontrollpunkte.
- `governance_controls.json` – Strukturierte Mapping-Tabelle der Azure-Kontrollen auf EU AI Act, DSGVO und ISO/IEC 42001.
- `azure_governance_policy.rego` – Automatisierte Rego-Prüfregeln für Azure-Ressourcen-Metadaten (Region, Encryption, Classification, Private Endpoint).
- `README.md` – Einstieg und Übersicht.
