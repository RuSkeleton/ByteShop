"""Fail closed on audit findings. The demo adds only a synthetic record."""

import json
import os
from pathlib import Path

report = json.loads(Path("reports/audit.json").read_text())
issues = [v for dep in report["dependencies"] for v in dep["vulns"]]
if os.getenv("DEMO") == "demo/security":
    issues.append({"id": "SYNTHETIC-DEMO", "severity": "CRITICAL"})
Path("reports/policy.json").write_text(json.dumps(issues))
if issues:
    raise SystemExit(f"Security gate failed: {issues}")
