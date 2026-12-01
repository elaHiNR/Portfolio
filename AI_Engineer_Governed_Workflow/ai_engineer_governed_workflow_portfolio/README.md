# Governed AI Engineer Workflow (Risk Check, Guardrails & Audit Trail)

Author: Helia Niroomand Rad (`helia.n.rad@gmail.com`)


Dieses Portfolio-Projekt zeigt aus Sicht eines **AI Engineers** einen nachvollziehbaren, governance-konformen KI-Workflow (z. B. für RAG- / Assistenz- oder Entscheidungsunterstützungs-Pipelines).

## Kernfunktionen
- **Pre-Flight Governance & Risk Gate:** Prüft vor der Ausführung Metadaten wie Risikostufe (`minimal`, `limited`, `high_risk`), PII/personenbezogene Daten sowie `human_oversight`.
- **Input/Output-Guardrails:** Filtert offensichtliche Prompt-Injection-Muster und prüft Ausgaben auf Vollständigkeit/Sicherheitshinweise.
- **Strukturiertes Audit-Logging:** Erzeugt einen nachvollziehbaren Prüf- und Ausführungsdatensatz (`audit_log.json`) für Governance- und Compliance-Nachweise.

## Dateien im Ordner
- `governed_ai_pipeline.py` – Ausführbares Python-Modul mit Governance-Gate, Guardrails und Audit-Protokoll.
- `sample_request.json` – Beispiel-Anfrage für einen KI-Workflow.
- `test_governed_ai_pipeline.py` – Unit-Tests (`unittest`) für Freigabe, Blockierung und Audit-Log.
- `README.md` – Dokumentation.
