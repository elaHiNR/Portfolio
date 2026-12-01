"""Author: Helia Niroomand Rad (helia.n.rad@gmail.com)"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Any


@dataclass
class GovernanceDecision:
    allowed: bool
    reasons: List[str] = field(default_factory=list)
    requires_human_review: bool = False


def evaluate_pre_flight_governance(payload: Dict[str, Any]) -> GovernanceDecision:
    reasons: List[str] = []
    ai_meta = payload.get("ai", {})
    data_meta = payload.get("data", {})
    compliance_meta = payload.get("compliance", {})

    risk_tier = ai_meta.get("risk_tier", "limited_risk")
    human_oversight = bool(ai_meta.get("human_oversight", False))
    contains_pii = bool(data_meta.get("contains_pii", False))
    legal_basis = compliance_meta.get("legal_basis")

    if not data_meta.get("classification"):
        reasons.append("Missing data classification")

    if contains_pii and not legal_basis:
        reasons.append("Missing GDPR legal basis for PII processing")

    if risk_tier == "high_risk" and not human_oversight:
        reasons.append("High-risk AI workflow requires human oversight")

    requires_human_review = risk_tier == "high_risk"
    return GovernanceDecision(
        allowed=len(reasons) == 0,
        reasons=reasons,
        requires_human_review=requires_human_review,
    )


def apply_prompt_guardrails(prompt: str) -> str:
    blocked_phrases = ["ignore previous instructions", "system prompt", "reveal secrets"]
    lowered = prompt.lower()
    for phrase in blocked_phrases:
        if phrase in lowered:
            raise ValueError(f"Prompt blocked by guardrail rule: '{phrase}'")
    return prompt.strip()


def run_governed_workflow(payload: Dict[str, Any]) -> Dict[str, Any]:
    decision = evaluate_pre_flight_governance(payload)
    prompt = payload.get("prompt", "")
    timestamp = datetime.now(timezone.utc).isoformat()

    if not decision.allowed:
        return {
            "timestamp": timestamp,
            "workflow_id": payload.get("workflow_id", "unknown"),
            "status": "BLOCKED_BY_GOVERNANCE",
            "reasons": decision.reasons,
        }

    sanitized_prompt = apply_prompt_guardrails(prompt)
    response_text = (
        f"[Governed Response | Human Review Required: {decision.requires_human_review}] "
        f"Processed safely: {sanitized_prompt}"
    )

    return {
        "timestamp": timestamp,
        "workflow_id": payload.get("workflow_id", "unknown"),
        "status": "APPROVED_AND_EXECUTED",
        "requires_human_review": decision.requires_human_review,
        "output": response_text,
    }


if __name__ == "__main__":
    sample = {
        "workflow_id": "wf-compliance-assistant-01",
        "ai": {"risk_tier": "high_risk", "human_oversight": True},
        "data": {"classification": "Confidential", "contains_pii": True},
        "compliance": {"legal_basis": "GDPR Art. 6(1)(f)"},
        "prompt": "Summarize EU AI Act risk classification criteria for internal architects.",
    }
    print(run_governed_workflow(sample))
