#!/usr/bin/env python3
"""Lightweight governance validator for Data Catalog, GDPR/PII, and Data Quality YAML specs.

Author: Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


ALLOWED_SENSITIVITY = {"PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"}
ALLOWED_LAWFUL_BASIS = {
    "NOT_APPLICABLE",
    "CONSENT_ART_6_1_A",
    "CONTRACT_ART_6_1_B",
    "LEGAL_OBLIGATION_ART_6_1_C",
    "LEGITIMATE_INTEREST_ART_6_1_F",
}
ALLOWED_PII_CATEGORIES = {"DIRECT_IDENTIFIER", "QUASI_IDENTIFIER", "SENSITIVE_SPECIAL_CAT"}
ALLOWED_HANDLING = {"MASKED", "HASHED_SALTED", "TOKENIZED", "ACCESS_CONTROLLED"}
ALLOWED_DIMENSIONS = {"COMPLETENESS", "VALIDITY", "UNIQUENESS", "FRESHNESS", "CONSISTENCY"}


def _parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    lower = val.lower()
    if lower == "true":
        return True
    if lower == "false":
        return False
    if val == "[]":
        return []
    if val == "{}":
        return {}
    try:
        if "." in val:
            return float(val)
        return int(val)
    except ValueError:
        return val


def parse_simple_yaml(text: str) -> Dict[str, Any]:
    """Parse clean indentation-based YAML subset used in governance metadata files."""
    lines: List[Tuple[int, str]] = []
    for line in text.splitlines():
        stripped_comment = line.split("#", 1)[0].rstrip()
        if not stripped_comment.strip():
            continue
        indent = len(stripped_comment) - len(stripped_comment.lstrip(" "))
        lines.append((indent, stripped_comment.lstrip(" ")))

    def parse_block(idx: int, min_indent: int) -> Tuple[Any, int]:
        if idx >= len(lines):
            return {}, idx
        current_indent, content = lines[idx]
        if current_indent < min_indent:
            return {}, idx

        if content.startswith("- "):
            items: List[Any] = []
            while idx < len(lines):
                c_indent, c_text = lines[idx]
                if c_indent < current_indent or not c_text.startswith("- "):
                    break
                after_dash = c_text[2:].strip()
                if not after_dash:
                    val, idx = parse_block(idx + 1, c_indent + 1)
                    items.append(val)
                elif ":" in after_dash and not after_dash.startswith("http"):
                    key, rest = after_dash.split(":", 1)
                    obj: Dict[str, Any] = {}
                    rest = rest.strip()
                    if rest:
                        obj[key.strip()] = _parse_scalar(rest)
                        idx += 1
                    else:
                        sub_val, idx = parse_block(idx + 1, c_indent + 2)
                        obj[key.strip()] = sub_val
                    while idx < len(lines):
                        n_indent, n_text = lines[idx]
                        if n_indent <= c_indent or n_text.startswith("- "):
                            break
                        if ":" in n_text:
                            nk, nrest = n_text.split(":", 1)
                            nrest = nrest.strip()
                            if nrest:
                                obj[nk.strip()] = _parse_scalar(nrest)
                                idx += 1
                            else:
                                sub_v, idx = parse_block(idx + 1, n_indent + 1)
                                obj[nk.strip()] = sub_v
                        else:
                            idx += 1
                    items.append(obj)
                else:
                    items.append(_parse_scalar(after_dash))
                    idx += 1
            return items, idx

        mapping: Dict[str, Any] = {}
        while idx < len(lines):
            c_indent, c_text = lines[idx]
            if c_indent < current_indent or c_text.startswith("- "):
                break
            if ":" in c_text:
                key, rest = c_text.split(":", 1)
                k = key.strip()
                rest = rest.strip()
                if rest:
                    mapping[k] = _parse_scalar(rest)
                    idx += 1
                else:
                    child_val, idx = parse_block(idx + 1, c_indent + 1)
                    mapping[k] = child_val
            else:
                idx += 1
        return mapping, idx

    parsed, _ = parse_block(0, 0)
    return parsed if isinstance(parsed, dict) else {}


def validate_metadata(doc: Dict[str, Any]) -> List[str]:
    """Validate governance metadata completeness, GDPR/PII rules, and DQ thresholds."""
    errors: List[str] = []

    for req_key in [
        "data_product_id",
        "name",
        "domain",
        "owner",
        "steward",
        "classification",
        "gdpr_pii",
        "data_quality_rules",
    ]:
        if req_key not in doc or doc[req_key] in (None, "", []):
            errors.append(f"Missing required field: '{req_key}'")

    classification = doc.get("classification") or {}
    sens = classification.get("sensitivity_level")
    if sens not in ALLOWED_SENSITIVITY:
        errors.append(f"Invalid sensitivity_level: {sens}")
    if classification.get("validated") is not True:
        errors.append("Classification must be explicitly validated ('validated: true')")

    gdpr = doc.get("gdpr_pii") or {}
    contains_pii = gdpr.get("contains_pii")
    if not isinstance(contains_pii, bool):
        errors.append("gdpr_pii.contains_pii must be a boolean")
    if gdpr.get("ropa_tracked") is not True:
        errors.append("gdpr_pii.ropa_tracked must be true for governed data products")

    lawful = gdpr.get("lawful_basis")
    if lawful not in ALLOWED_LAWFUL_BASIS:
        errors.append(f"Invalid gdpr_pii.lawful_basis: {lawful}")

    pii_fields = gdpr.get("pii_fields") or []
    if contains_pii is True:
        if lawful in (None, "", "NOT_APPLICABLE"):
            errors.append("PII dataset requires a valid GDPR Art. 6 lawful_basis other than NOT_APPLICABLE")
        if len(pii_fields) == 0:
            errors.append("PII dataset must list at least one entry in gdpr_pii.pii_fields")
        if sens in ("PUBLIC", "INTERNAL"):
            errors.append(f"PII dataset cannot have sensitivity_level '{sens}'")

    for idx, pf in enumerate(pii_fields):
        if pf.get("pii_category") not in ALLOWED_PII_CATEGORIES:
            errors.append(f"pii_fields[{idx}] invalid pii_category: {pf.get('pii_category')}")
        if pf.get("handling") not in ALLOWED_HANDLING:
            errors.append(f"pii_fields[{idx}] invalid handling: {pf.get('handling')}")

    dq_rules = doc.get("data_quality_rules") or []
    if not isinstance(dq_rules, list) or len(dq_rules) == 0:
        errors.append("At least one data quality rule is required")
    else:
        seen_ids = set()
        for idx, rule in enumerate(dq_rules):
            rid = rule.get("rule_id")
            if not rid:
                errors.append(f"data_quality_rules[{idx}] missing rule_id")
            elif rid in seen_ids:
                errors.append(f"Duplicate data quality rule_id: {rid}")
            else:
                seen_ids.add(rid)

            dim = rule.get("dimension")
            if dim not in ALLOWED_DIMENSIONS:
                errors.append(f"Rule {rid} has invalid dimension: {dim}")

            rate = rule.get("min_pass_rate")
            if not isinstance(rate, (int, float)) or not (0.0 <= float(rate) <= 1.0):
                errors.append(f"Rule {rid} min_pass_rate must be between 0.0 and 1.0")

            if dim == "FRESHNESS":
                age = rule.get("max_age_hours")
                if not isinstance(age, (int, float)) or float(age) <= 0:
                    errors.append(f"FRESHNESS rule {rid} requires positive max_age_hours")

    return errors


def main(argv: List[str]) -> int:
    if len(argv) < 2:
        print("Usage: python3 validate_governance_metadata.py <path/to/metadata.yaml> [--json]")
        return 2

    target = Path(argv[1])
    as_json = "--json" in argv[2:]
    if not target.exists():
        print(f"File not found: {target}", file=sys.stderr)
        return 2

    doc = parse_simple_yaml(target.read_text(encoding="utf-8"))
    errors = validate_metadata(doc)

    report = {
        "file": str(target),
        "data_product_id": doc.get("data_product_id"),
        "passed": len(errors) == 0,
        "error_count": len(errors),
        "errors": errors,
    }

    if as_json:
        print(json.dumps(report, indent=2))
    else:
        if report["passed"]:
            print(f"[PASS] {target} ({report['data_product_id']}) - 0 governance errors.")
        else:
            print(f"[FAIL] {target} ({report['data_product_id']}) - {len(errors)} error(s):")
            for err in errors:
                print(f"  - {err}")

    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
