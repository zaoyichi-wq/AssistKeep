#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
javac -encoding UTF-8 --release 8 -d "$work" app/src/dev/assistkeep/guard/Policy.java app/src/dev/assistkeep/guard/PanelPlan.java tests/PolicyTest.java
java -cp "$work" dev.assistkeep.guard.PolicyTest
python3 -B -m unittest discover -s tests -p 'test_*.py' -v
