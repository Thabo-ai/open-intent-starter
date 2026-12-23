"""CLI: validate the law, simulate society.

    python3 -m engine validate
    python3 -m engine preflight [--id refunds] [--attest <prerequisite-id>]
    python3 -m engine refund --requester ada --amount 120 --approver sam --approver-role manager
    python3 -m engine demo
"""

import argparse
import json
import sys

from .engine import (
    Refused,
    evaluate_refund,
    load_contract,
    load_manifest,
    load_prerequisites,
    preflight,
    record_receipt,
    validate_all,
)


def _refunds():
    contract = load_contract("refunds")
    return contract, load_manifest("refunds-default", contract)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="engine", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate", help="validate all contracts, manifests and prerequisites declarations")
    pre = sub.add_parser("preflight", help="verify declared prerequisites before a phase begins (Principle 15)")
    pre.add_argument("--id", default="refunds", help="prerequisites declaration id")
    pre.add_argument("--attest", action="append", default=[], metavar="PREREQUISITE_ID",
                     help="operator attestation for a human-act/hardware prerequisite; repeatable")
    sub.add_parser("demo", help="run a small refund simulation")
    refund = sub.add_parser("refund", help="simulate one refund decision")
    refund.add_argument("--requester", required=True)
    refund.add_argument("--amount", type=float, required=True)
    refund.add_argument("--approver")
    refund.add_argument("--approver-role")
    args = parser.parse_args(argv)

    try:
        if args.command == "validate":
            checked, errors = validate_all()
            for name in checked:
                print(f"  checked {name}")
            if errors:
                for error in errors:
                    print(f"REFUSED: {error}", file=sys.stderr)
                return 1
            print("All contracts satisfy the schema; all manifests satisfy their contracts; all prerequisites declarations satisfy theirs.")
            return 0

        if args.command == "preflight":
            report = preflight(load_prerequisites(args.id), attestations=args.attest)
            record_receipt(report)
            for result in report["results"]:
                mark = "ok  " if result["status"] == "present" else "MISS"
                print(f"  [{mark}] {result['id']} ({result['category']}): {result['detail']}")
            for item in report["blocked"]:
                print(f"BLOCKED: {item['id']} — {item['description']} "
                      f"Provider: {item['provider']}. Blocks: {item['blocks']}. "
                      f"Substitute: {item['substitute']}.", file=sys.stderr)
            print(f"Preflight {report['decision']} for {report['declaration']}. {report['completeness']}.")
            return 1 if report["blocked"] else 0

        contract, manifest = _refunds()
        if args.command == "refund":
            request = {"requester": args.requester, "amount_usd": args.amount}
            if args.approver:
                request["approver"] = args.approver
            if args.approver_role:
                request["approver_role"] = args.approver_role
            receipt = evaluate_refund(request, contract, manifest)
            record_receipt(receipt)
            print(json.dumps(receipt, indent=2))
            return 0

        if args.command == "demo":
            scenarios = [
                {"requester": "ada", "amount_usd": 25},
                {"requester": "ada", "amount_usd": 120},
                {"requester": "ada", "amount_usd": 120, "approver": "ada", "approver_role": "manager"},
                {"requester": "ada", "amount_usd": 120, "approver": "sam", "approver_role": "manager"},
            ]
            print(f"Society, under {contract['id']}@{contract['version']} "
                  f"at {manifest['id']}@{manifest['version']} "
                  f"(threshold ${manifest['values']['auto_approve_threshold_usd']}):\n")
            for request in scenarios:
                receipt = evaluate_refund(request, contract, manifest)
                record_receipt(receipt)
                who = f", approver {request['approver']}" if "approver" in request else ""
                print(f"  {request['requester']} requests ${request['amount_usd']}{who}"
                      f"\n    -> {receipt['decision']}: {receipt['reason']}")
            print("\nReceipts appended to receipts.jsonl — the public record.")
            return 0
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
