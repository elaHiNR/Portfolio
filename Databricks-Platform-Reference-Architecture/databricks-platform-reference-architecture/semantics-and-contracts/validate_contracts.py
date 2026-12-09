"""Automated CI Validator for Data Contracts & Semantic Models.

Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

from pathlib import Path
import sys
import yaml

BASE_DIR = Path(__file__).resolve().parent


def validate_data_contract(contract_path: Path) -> list[str]:
    errors = []
    data = yaml.safe_load(contract_path.read_text(encoding="utf-8"))

    for key in ["dataContractSpecification", "id", "info", "servers", "models", "servicelevels"]:
        if key not in data:
            errors.append(f"Missing required top-level key in data_contract.yaml: '{key}'")

    info = data.get("info", {})
    if not info.get("owner") or not info.get("contact", {}).get("email"):
        errors.append("Data contract must specify both owner and contact.email")

    return errors


def validate_semantic_model(semantic_path: Path, contract_path: Path) -> list[str]:
    errors = []
    sem = yaml.safe_load(semantic_path.read_text(encoding="utf-8")).get("semanticModel", {})
    contract = yaml.safe_load(contract_path.read_text(encoding="utf-8"))

    contract_fields = set()
    for model in contract.get("models", {}).values():
        contract_fields.update(model.get("fields", {}).keys())

    for dim in sem.get("dimensions", []):
        col = dim.get("column")
        if col not in contract_fields:
            errors.append(f"Semantic dimension '{dim.get('name')}' references unknown column '{col}'")

    ontology_rel = sem.get("ontology_reference")
    if ontology_rel:
        ontology_path = BASE_DIR.parent / ontology_rel
        if not ontology_path.exists():
            errors.append(f"Referenced ontology file not found: {ontology_rel}")

    return errors


def main() -> int:
    contract_path = BASE_DIR / "data_contract.yaml"
    semantic_path = BASE_DIR / "semantic_model.yaml"

    errors = []
    errors.extend(validate_data_contract(contract_path))
    errors.extend(validate_semantic_model(semantic_path, contract_path))

    if errors:
        print("Contract & Semantic Validation FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("Contract, Semantic Model, and Ontology references validated successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
