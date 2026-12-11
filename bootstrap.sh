#!/bin/sh
# One command: validate the law, prove it, watch society behave.
set -e
cd "$(dirname "$0")"

echo "== Validating contracts against the schema, manifests against contracts =="
python3 -m engine validate

echo
echo "== Conformance tests =="
python3 -m unittest discover -s tests -v

echo
echo "== Demo simulation =="
python3 -m engine demo

echo
echo "Green. Point an agent at tests/agent-behavior-scenarios.md next."
