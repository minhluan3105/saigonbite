"""Run the test suite and write the test case table for report section 5.1.

    .venv/bin/python scripts/test_report.py

Writes docs/testing/test-run.txt (raw output of `manage.py test -v 2`) and
docs/testing/test-cases.md (ID, use case, post-condition tested, input,
expected, actual, pass/fail). Input/Expected come from each test's docstring;
Actual is what the test observed (ordering/tests/base.py record()); Pass/Fail
comes from the test runner output.
"""

import inspect
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")


def main():
    record = Path(tempfile.mkdtemp()) / "actual.jsonl"
    env = dict(os.environ, SAIGONBITE_RECORD=str(record))
    run = subprocess.run([sys.executable, "manage.py", "test", "ordering", "-v", "2"],
                         cwd=ROOT, env=env, capture_output=True, text=True)
    output = run.stderr + run.stdout
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    out_dir = ROOT / "docs" / "testing"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%d/%m/%Y %H:%M")
    (out_dir / "test-run.txt").write_text(
        f"# python manage.py test ordering -v 2   ({stamp}, commit {commit})\n\n" + output,
        encoding="utf-8")

    status = {m.group(1): m.group(2) for m in
              re.finditer(r"^((?:UC\d|INT)-TC\d\d) \|.*\.\.\. (ok|FAIL|ERROR)$", output, re.M)}
    actual = {}
    if record.exists():
        for line in record.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            actual[row["id"]] = row["actual"]

    import django
    django.setup()
    from ordering.tests import test_integration, test_uc3_place_order, test_uc7_confirm_reject

    cases = []
    for module in (test_uc3_place_order, test_uc7_confirm_reject, test_integration):
        for _, cls in inspect.getmembers(module, inspect.isclass):
            for name, fn in inspect.getmembers(cls, inspect.isfunction):
                if name.startswith("test_") and fn.__doc__ and "|" in fn.__doc__.splitlines()[0]:
                    doc = inspect.cleandoc(fn.__doc__).splitlines()
                    tid, title = [s.strip() for s in doc[0].split("|", 1)]
                    fields = {k: v for k, v in (l.split(":", 1) for l in doc[1:] if ":" in l)}
                    cases.append((tid, title, fields.get("Input", "").strip(),
                                  fields.get("Expected", "").strip()))
    cases.sort(key=lambda c: (c[0].startswith("INT"), c[0]))

    passed = sum(1 for c in cases if status.get(c[0]) == "ok")
    lines = [
        "# Test cases and results (report section 5.1)", "",
        f"Run: {stamp} · commit `{commit}` · fresh in-memory SQLite database loaded with "
        f"`seed_demo` for every test class · **{passed}/{len(cases)} passed**.", "",
        "| ID | Use case | Post-condition / scenario tested | Input / steps | Expected result | Actual result | Pass / Fail |",
        "|---|---|---|---|---|---|---|",
    ]
    for tid, title, inp, exp in cases:
        uc = "UC3 + UC7" if tid.startswith("INT") else tid.split("-")[0]
        res = {"ok": "Pass", "FAIL": "Fail", "ERROR": "Fail (error)"}.get(status.get(tid), "Not run")
        cell = lambda s: s.replace("|", "\\|")
        lines.append(f"| {tid} | {uc} | {cell(title)} | {cell(inp)} | {cell(exp)} | "
                     f"{cell(actual.get(tid, '—'))} | {res} |")
    lines += ["", "Raw runner output: `docs/testing/test-run.txt`. "
              "Test code: `ordering/tests/` (base.py, test_uc3_place_order.py, "
              "test_uc7_confirm_reject.py, test_integration.py)."]
    (out_dir / "test-cases.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{passed}/{len(cases)} passed; wrote docs/testing/test-cases.md and test-run.txt")
    return 0 if run.returncode == 0 and passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
