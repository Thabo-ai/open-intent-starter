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
    for path in sorted((SDK / "prerequisites").glob("*.prerequisites.json")):
        declaration = load_json(path)
        checked.append(f"prerequisites {declaration.get('id')}@{declaration.get('version')}")
        errors += [f"{path.name}: {e}" for e in validate_prerequisites(declaration)]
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


# ------------------------------------------------------------- prerequisites
# Principle 15: declare the starting point. A prerequisites declaration is
# data (schema-validated, diffable); preflight is code that verifies the
# declared inputs before a phase begins and fails closed. Completeness of
# the list is Taped forever — no engine can prove everything was declared.
# Format and refusal are Locked: schema plus tests.

def load_prerequisites_schema():
    return load_json(SDK / "schema" / "prerequisites.schema.json")


def validate_prerequisites(declaration):
    """Schema violations plus the rules the schema subset cannot state:
    unique ids, artifacts pinned by source and hash, access by reference."""
    errors = validate_against_schema(declaration, load_prerequisites_schema())
    seen = set()
    for entry in declaration.get("prerequisites", []):
        if not isinstance(entry, dict):
            continue
        entry_id = entry.get("id")
        if entry_id in seen:
            errors.append(f"prerequisites.{entry_id}: duplicate id refused")
        seen.add(entry_id)
        verification = entry.get("verification", {})
        if entry.get("category") == "artifact":
            if verification.get("kind") != "file":
                errors.append(f"prerequisites.{entry_id}: artifacts verify by file")
            if not verification.get("source") or not verification.get("sha256"):
                errors.append(
                    f"prerequisites.{entry_id}: artifacts are pinned by source and sha256, never 'the latest'"
                )
        if verification.get("kind") in ("command", "file", "env") and not verification.get("target"):
            errors.append(f"prerequisites.{entry_id}: verification kind {verification.get('kind')} needs a target")
    return errors


def load_prerequisites(declaration_id):
    for path in sorted((SDK / "prerequisites").glob("*.prerequisites.json")):
        declaration = load_json(path)
        if declaration.get("id") == declaration_id:
            errors = validate_prerequisites(declaration)
            if errors:
                raise Refused(f"prerequisites {declaration_id!r} refused: " + "; ".join(errors))
            return declaration
    raise Refused(f"no prerequisites declaration with id {declaration_id!r}")


def check_prerequisite(entry, root=None, env=None, attestations=()):
    """Verify one declared input. Returns (status, detail) where status is
    'present' or 'missing'. Never invents a substitute; never reads a
    secret's value (env checks presence only)."""
    import hashlib
    import os
    import shutil

    root = Path(root) if root else ROOT
    env = os.environ if env is None else env
    verification = entry["verification"]
    kind, target = verification["kind"], verification.get("target")
    if kind == "command":
        found = shutil.which(target)
        return ("present", found) if found else ("missing", f"command {target!r} not on PATH")
    if kind == "file":
        path = root / target
        if not path.is_file():
            return "missing", f"file {target!r} not present"
        expected = verification.get("sha256")
        if expected:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != expected:
                return "missing", f"file {target!r} hash mismatch (declared {expected[:12]}…, found {digest[:12]}…)"
            return "present", f"{target} sha256 verified"
        return "present", target
    if kind == "env":
        return ("present", f"{target} is set") if env.get(target) else ("missing", f"environment variable {target} not set (reference only; value never read)")
    if kind == "attestation":
        if entry["id"] in attestations:
            return "present", "operator attested"
        return "missing", "operator attestation required — the agent cannot attest its own prerequisites"
    return "missing", f"unknown verification kind {kind!r} refused"


def preflight(declaration, root=None, env=None, attestations=()):
    """Check every declared prerequisite. Returns a receipt-shaped report;
    'blocked' names each missing input, who provides it, and what it gates."""
    results, blocked = [], []
    for entry in declaration["prerequisites"]:
        status, detail = check_prerequisite(entry, root=root, env=env, attestations=attestations)
        results.append({"id": entry["id"], "category": entry["category"], "status": status, "detail": detail})
        if status != "present":
            blocked.append({
                "id": entry["id"], "category": entry["category"],
                "description": entry["description"], "provider": entry["provider"],
                "blocks": entry["blocks"], "substitute": entry["substitute"], "detail": detail,
            })
    return {
        "receipt": "preflight",
        "at": datetime.now(timezone.utc).isoformat(),
        "declaration": f"{declaration['id']}@{declaration['version']}",
        "project": declaration["project"],
        "decision": "blocked" if blocked else "clear",
        "results": results,
        "blocked": blocked,
        "completeness": "Taped — preflight proves declared inputs, never that everything was declared (Principle 3)",
    }
