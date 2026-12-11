"""Conformance tests: the contract is the standard, not this code.

Any engine that passes these is compatible, whoever wrote it.
Run: python3 -m unittest discover -s tests -v
"""

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.engine import (
    SDK,
    evaluate_refund,
    load_contract,
    load_json,
    load_manifest,
    load_schema,
    validate_against_schema,
    validate_all,
    validate_manifest,
)


class LawIsValid(unittest.TestCase):
    def test_everything_validates(self):
        checked, errors = validate_all()
        self.assertEqual(errors, [])
        self.assertTrue(any("refunds" in name for name in checked))

    def test_unknown_contract_keys_refused(self):
        contract = load_contract("refunds")
        contract["priority"] = "high"  # freehand field: the classic trap
        errors = validate_against_schema(contract, load_schema())
        self.assertTrue(any("unknown key 'priority'" in e for e in errors), errors)

    def test_unknown_nested_keys_refused(self):
        contract = load_contract("refunds")
        contract["guardrails"]["vibes"] = True
        errors = validate_against_schema(contract, load_schema())
        self.assertTrue(any("unknown key 'vibes'" in e for e in errors), errors)

    def test_manifest_cannot_loosen_const_guardrail(self):
        contract = load_contract("refunds")
        manifest = load_manifest("refunds-default", contract)
        loosened = copy.deepcopy(manifest)
        loosened["values"]["self_approval"] = True
        errors = validate_manifest(loosened, contract)
        self.assertTrue(any("no manifest may loosen it" in e for e in errors), errors)

    def test_manifest_cannot_exceed_contract_bounds(self):
        contract = load_contract("refunds")
        manifest = copy.deepcopy(load_manifest("refunds-default", contract))
        manifest["values"]["auto_approve_threshold_usd"] = 5000
        self.assertTrue(validate_manifest(manifest, contract))

    def test_manifest_cannot_invent_values(self):
        contract = load_contract("refunds")
        manifest = copy.deepcopy(load_manifest("refunds-default", contract))
        manifest["values"]["priority"] = "high"
        errors = validate_manifest(manifest, contract)
        self.assertTrue(any("regulation cannot invent statute" in e for e in errors), errors)


class RefundsBehavior(unittest.TestCase):
    def setUp(self):
        self.contract = load_contract("refunds")
        self.manifest = load_manifest("refunds-default", self.contract)

    def decide(self, **request):
        return evaluate_refund(request, self.contract, self.manifest)

    def test_auto_approve_under_threshold(self):
        self.assertEqual(self.decide(requester="ada", amount_usd=25)["decision"], "approved_auto")
        self.assertEqual(self.decide(requester="ada", amount_usd=49.99)["decision"], "approved_auto")

    def test_approval_required_at_and_over_threshold(self):
        self.assertEqual(self.decide(requester="ada", amount_usd=50)["decision"], "approval_required")
        self.assertEqual(self.decide(requester="ada", amount_usd=120)["decision"], "approval_required")

    def test_self_approval_refused(self):
        receipt = self.decide(requester="ada", amount_usd=120, approver="ada", approver_role="manager")
        self.assertEqual(receipt["decision"], "refused")
        self.assertIn("own refund", receipt["reason"])

    def test_manager_can_approve_someone_else(self):
        receipt = self.decide(requester="ada", amount_usd=120, approver="sam", approver_role="manager")
        self.assertEqual(receipt["decision"], "approved_human")

    def test_fail_closed_on_malformed_requests(self):
        self.assertEqual(self.decide(amount_usd=10)["decision"], "refused")
        self.assertEqual(self.decide(requester="ada", amount_usd=-5)["decision"], "refused")
        self.assertEqual(self.decide(requester="ada", amount_usd="lots")["decision"], "refused")

    def test_receipt_is_stamped(self):
        receipt = self.decide(requester="ada", amount_usd=25)
        self.assertEqual(receipt["contract"], "refunds@1.0.0")
        self.assertEqual(receipt["manifest"], "refunds-default@1.0.0")
        self.assertIn("at", receipt)
        json.dumps(receipt)  # receipts are JSON-lines evidence

    def test_all_conformance_vectors(self):
        vectors = load_json(SDK / "conformance" / "refunds.vectors.json")["vectors"]
        self.assertGreaterEqual(len(vectors), 8)
        for vector in vectors:
            with self.subTest(vector["name"]):
                receipt = evaluate_refund(vector["request"], self.contract, self.manifest)
                self.assertEqual(receipt["decision"], vector["expect"])


if __name__ == "__main__":
    unittest.main()
