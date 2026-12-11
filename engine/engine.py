"""A small fail-closed execution engine for Open Intent contracts.

The validator implements the subset of JSON Schema this repo uses
(type, required, properties, additionalProperties, enum, const via
contract parameters, minimum/maximum, minLength, minItems, items,
pattern) so the starter has zero dependencies. Swap in a full JSON
Schema library when the schema outgrows the subset — the contracts
will not notice.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SDK = ROOT / "sdk"


class Refused(Exception):
    """Raised whenever the law does not clearly permit something."""


# ---------------------------------------------------------------- schema

_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
    "number": (int, float),
    "integer": int,
}


def _type_ok(value, name):
    if name == "boolean":
        return isinstance(value, bool)
    if name in ("number", "integer"):
        return isinstance(value, _TYPES[name]) and not isinstance(value, bool)
    return isinstance(value, _TYPES[name])


def validate_against_schema(value, schema, path="$"):
    """Return a list of violations; empty means valid. Fail-closed:
    anything the schema does not clearly allow is a violation."""
    errors = []
    expected = schema.get("type")
    if expected and not _type_ok(value, expected):
        return [f"{path}: expected {expected}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not in {schema['enum']}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: shorter than minLength")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: {value} below minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: {value} above maximum {schema['maximum']}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: fewer than minItems")
        for i, item in enumerate(value):
            if "items" in schema:
                errors += validate_against_schema(item, schema["items"], f"{path}[{i}]")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required key {key!r}")
        additional = schema.get("additionalProperties", True)
        for key, item in value.items():
            if key in props:
                errors += validate_against_schema(item, props[key], f"{path}.{key}")
            elif additional is False:
                errors.append(f"{path}: unknown key {key!r} refused")
            elif isinstance(additional, dict):
                errors += validate_against_schema(item, additional, f"{path}.{key}")
    return errors


# ---------------------------------------------------------------- loading

def load_json(path):
    with open(path) as fh:
        return json.load(fh)


def load_schema():
    return load_json(SDK / "schema" / "contract.schema.json")


def load_contract(contract_id):
    contract = load_json(SDK / "contracts" / f"{contract_id}.contract.json")
    errors = validate_against_schema(contract, load_schema())
    if errors:
        raise Refused(f"contract {contract_id!r} violates the contract schema: " + "; ".join(errors))
    return contract


def validate_manifest(manifest, contract):
    """A manifest may only fill in what its contract allows."""
    errors = []
    if manifest.get("contract_id") != contract["id"]:
        errors.append("manifest contract_id does not match contract")
    if manifest.get("contract_version") != contract["version"]:
        errors.append(
            f"manifest targets contract {manifest.get('contract_version')}, "
            f"contract is {contract['version']} — re-vendor deliberately"
        )
    values = manifest.get("values", {})
    params = contract["parameters"]
    for key in values:
        if key not in params:
            errors.append(f"values.{key}: unknown value refused — regulation cannot invent statute")
    for key, spec in params.items():
        if key not in values:
            if spec["required"]:
                errors.append(f"values.{key}: required by contract, missing")
            continue
        value = values[key]
        if not _type_ok(value, spec["type"]):
            errors.append(f"values.{key}: expected {spec['type']}")
            continue
        if "const" in spec and value != spec["const"]:
            errors.append(f"values.{key}: contract fixes this to {spec['const']!r}; no manifest may loosen it")
        if "enum" in spec and value not in spec["enum"]:
            errors.append(f"values.{key}: {value!r} not in {spec['enum']}")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if "minimum" in spec and value < spec["minimum"]:
                errors.append(f"values.{key}: below contract minimum {spec['minimum']}")
            if "maximum" in spec and value > spec["maximum"]:
                errors.append(f"values.{key}: above contract maximum {spec['maximum']}")
    return errors


def load_manifest(manifest_id, contract):
    for path in sorted((SDK / "manifests").glob("*.manifest.json")):
        manifest = load_json(path)
        if manifest.get("id") == manifest_id:
            errors = validate_manifest(manifest, contract)
            if errors:
                raise Refused(f"manifest {manifest_id!r} refused: " + "; ".join(errors))
            return manifest
    raise Refused(f"no manifest with id {manifest_id!r}")


def validate_all():
    """Validate every contract against the schema and every manifest
    against its contract. Returns (checked, errors)."""
    schema = load_schema()
    checked, errors = [], []
    contracts = {}
    for path in sorted((SDK / "contracts").glob("*.contract.json")):
        contract = load_json(path)
        found = validate_against_schema(contract, schema)
        checked.append(f"contract {contract.get('id')}@{contract.get('version')}")
        errors += [f"{path.name}: {e}" for e in found]
        if not found:
            contracts[contract["id"]] = contract
    for path in sorted((SDK / "manifests").glob("*.manifest.json")):
        manifest = load_json(path)
        checked.append(f"manifest {manifest.get('id')}@{manifest.get('version')}")
        contract = contracts.get(manifest.get("contract_id"))
        if contract is None:
            errors.append(f"{path.name}: no valid contract {manifest.get('contract_id')!r}")
        else:
            errors += [f"{path.name}: {e}" for e in validate_manifest(manifest, contract)]
    return checked, errors


# ---------------------------------------------------------------- refunds

def evaluate_refund(request, contract, manifest):
    """Enforce the refunds contract at the manifest's values.

    Fail-closed: anything malformed or unclassifiable is refused, with
    a receipt saying why. Returns the receipt dict.
    """
    values = manifest["values"]
    threshold = values["auto_approve_threshold_usd"]
    requester = request.get("requester")
    amount = request.get("amount_usd")
    approver = request.get("approver")
    approver_role = request.get("approver_role")

    def decide():
        if not requester or not isinstance(requester, str):
            return "refused", "missing requester"
        if not isinstance(amount, (int, float)) or isinstance(amount, bool) or amount <= 0:
            return "refused", "amount must be a positive number"
        if amount < threshold:
            return "approved_auto", f"under the ${threshold} auto-approve threshold"
        if not approver:
            return "approval_required", f"at or over ${threshold}; a human approver is required"
        if approver == requester and not values["self_approval"]:
            return "refused", "nobody can approve their own refund (separation of duties)"
        if approver_role != values["approver_role"]:
            return "refused", f"approver must hold role {values['approver_role']!r}"
        return "approved_human", f"approved by {approver} ({approver_role})"

    decision, reason = decide()
    return {
        "receipt": "refund-decision",
        "at": datetime.now(timezone.utc).isoformat(),
        "contract": f"{contract['id']}@{contract['version']}",
        "manifest": f"{manifest['id']}@{manifest['version']}",
        "request": request,
        "decision": decision,
        "reason": reason,
    }


def record_receipt(receipt, path=None):
    """Append the receipt to the public record (JSON lines)."""
    path = Path(path) if path else ROOT / "receipts.jsonl"
    with open(path, "a") as fh:
        fh.write(json.dumps(receipt) + "\n")
    return path
