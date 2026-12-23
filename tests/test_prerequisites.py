"""Prerequisites conformance (Principle 15): format and refusal are
Locked; completeness is Taped and no test here pretends otherwise.

Run: python3 -m unittest discover -s tests -v
"""

import copy
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.engine import (
    check_prerequisite,
    load_prerequisites,
    preflight,
    validate_all,
    validate_prerequisites,
)


def declaration(entries):
    return {
        "id": "example",
        "version": "0.1.0",
        "schema_version": "1.0.0",
        "project": "example",
        "prerequisites": entries,
        "provenance": {"authored_by": "test", "issue": "issues/0002-prerequisites.md"},
    }


def entry(**overrides):
    base = {
        "id": "thing",
        "category": "environment",
        "description": "A thing the intent consumes.",
        "provider": "operator",
        "verification": {"kind": "command", "target": "python3"},
        "blocks": "bootstrap",
        "substitute": "none",
    }
    base.update(overrides)
    return base


class DeclarationIsLaw(unittest.TestCase):
    def test_shipped_declarations_validate(self):
        checked, errors = validate_all()
        self.assertEqual(errors, [])
        self.assertTrue(any("prerequisites refunds" in name for name in checked))
        self.assertTrue(any("prerequisites template" in name for name in checked))

    def test_unknown_keys_refused(self):
        decl = declaration([entry()])
        decl["priority"] = "high"
        self.assertTrue(any("unknown key 'priority'" in e for e in validate_prerequisites(decl)))

    def test_unknown_entry_keys_refused(self):
        decl = declaration([entry(vibes=True)])
        self.assertTrue(any("unknown key 'vibes'" in e for e in validate_prerequisites(decl)))

    def test_duplicate_ids_refused(self):
        decl = declaration([entry(), entry()])
        self.assertTrue(any("duplicate id" in e for e in validate_prerequisites(decl)))

    def test_artifact_must_be_pinned(self):
        unpinned = entry(category="artifact", verification={"kind": "file", "target": "image.bin"})
        errors = validate_prerequisites(declaration([unpinned]))
        self.assertTrue(any("pinned by source and sha256" in e for e in errors), errors)

    def test_bad_category_refused(self):
        decl = declaration([entry(category="luck")])
        self.assertTrue(validate_prerequisites(decl))


class PreflightFailsClosed(unittest.TestCase):
    def test_refunds_preflight_clear(self):
        report = preflight(load_prerequisites("refunds"))
        self.assertEqual(report["decision"], "clear")
        self.assertEqual(report["blocked"], [])

    def test_missing_command_blocks_and_names_provider(self):
        decl = declaration([entry(verification={"kind": "command", "target": "no-such-command-xyz"})])
        report = preflight(decl)
        self.assertEqual(report["decision"], "blocked")
        self.assertEqual(report["blocked"][0]["provider"], "operator")
        self.assertEqual(report["blocked"][0]["blocks"], "bootstrap")

    def test_file_hash_mismatch_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            artifact = Path(tmp) / "image.bin"
            artifact.write_bytes(b"actual bytes")
            pinned = entry(
                category="artifact",
                verification={
                    "kind": "file",
                    "target": "image.bin",
                    "source": "https://example.invalid/image.bin",
                    "sha256": hashlib.sha256(b"declared bytes").hexdigest(),
                },
            )
            status, detail = check_prerequisite(pinned, root=tmp)
            self.assertEqual(status, "missing")
            self.assertIn("hash mismatch", detail)
            pinned["verification"]["sha256"] = hashlib.sha256(b"actual bytes").hexdigest()
            status, _ = check_prerequisite(pinned, root=tmp)
            self.assertEqual(status, "present")

    def test_env_checks_presence_never_value(self):
        access = entry(category="access", verification={"kind": "env", "target": "EXAMPLE_TOKEN"})
        status, detail = check_prerequisite(access, env={})
        self.assertEqual(status, "missing")
        status, detail = check_prerequisite(access, env={"EXAMPLE_TOKEN": "s3cret-value"})
        self.assertEqual(status, "present")
        self.assertNotIn("s3cret-value", detail)

    def test_attestation_cannot_be_self_served(self):
        human = entry(category="human-act", verification={"kind": "attestation"})
        report = preflight(declaration([human]))
        self.assertEqual(report["decision"], "blocked")
        report = preflight(declaration([human]), attestations=["thing"])
        self.assertEqual(report["decision"], "clear")

    def test_completeness_rated_taped_in_receipt(self):
        report = preflight(declaration([entry()]))
        self.assertIn("Taped", report["completeness"])


if __name__ == "__main__":
    unittest.main()
