# Referenzarchitektur: Governed Azure Data & AI Platform

Author: Helia Niroomand Rad (`helia.n.rad@gmail.com`)


## 1. Kernkomponenten
1. **Identität & Zugriff (Entra ID + RBAC + PIM):** Rollenbasierte Zugriffe, Just-in-Time-Aktivierung und getrennte Verantwortlichkeiten (Data Owner, AI Lead, Security/BISO).
2. **Datenschicht (Azure Data Lake Storage Gen2 + Purview):** Zonenmodell (`raw`, `curated`, `ml-ready`), automatische Klassifizierung (*Public*, *Internal*, *Confidential*, *Restricted*) und Nachvollziehbarkeit (Lineage).
3. **KI- & Modellschicht (Azure AI Foundry / ML + Guardrails):** Isolierte Workspaces, Protokollierung von Prompts/Inputs/Outputs, Human-in-the-Loop-Freigaben für High-Risk-Szenarien und Modell-Versionierung.
4. **Netzwerk & Sicherheit (VNet Integration + Key Vault + Defender):** Keine öffentlichen Endpunkte auf sensiblen Datenspeichern, Schlüsselverwaltung im Key Vault und kontinuierliches Security-Monitoring.

## 2. Shift-Left Governance im CI/CD-Prozess
- Jede Infrastruktur- und Modell-Konfiguration durchläuft vor dem Merge/Deployment automatische Policy-Checks.
- Verstöße (z. B. fehlende Klassifizierung, deaktivierte Verschlüsselung, falsche Region) blockieren den Release-Schritt automatisch.
