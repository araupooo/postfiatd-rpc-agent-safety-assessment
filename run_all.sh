#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 checker/policy_checker.py | tee evidence/checker.log
sha256sum report.md README.md checker/policy_checker.py \
  checker/inventory.json evidence/checker.log > evidence/SHA256SUMS
cat evidence/SHA256SUMS
sha256sum -c evidence/SHA256SUMS
echo "run_all=PASS"
