
import json
import re
import yaml
from pathlib import Path


def mask_token(value):
    if not isinstance(value, str):
        return value

    return re.sub(
        r'(?i)(Bearer\s+)([A-Za-z0-9._~+/=-]+)',
        lambda m: m.group(1) + (
            "*" * max(0, len(m.group(2)) - 4) + m.group(2)[-4:]
        ),
        value
    )
BASE_DIR = Path(__file__).resolve().parent

OPENAPI_FILE = BASE_DIR / "sample_data/openapi.yaml"
TESTCASE_FILE = BASE_DIR / "reports/generated/testcases.json"
RESULT_FILE = BASE_DIR / "reports/results/results.json"
REPORT_FILE = BASE_DIR / "evidence/FR-06/bao_cao_phu.md"

with open(OPENAPI_FILE, encoding="utf-8") as f:
    spec = yaml.safe_load(f)

with open(TESTCASE_FILE, encoding="utf-8") as f:
    testcases = json.load(f)["testCases"]

with open(RESULT_FILE, encoding="utf-8") as f:
    results = json.load(f)

# Lay danh sach API trong OpenAPI
http_methods = {
    "get", "post", "put", "delete",
    "patch", "head", "options", "trace"
}

all_apis = set()

for path, methods in spec["paths"].items():
    for method in methods:
        if method.lower() in http_methods:
            all_apis.add((method.upper(), path))

# Lay danh sach API co ca kiem thu
tested_apis = {
    (tc["method"].upper(), tc["path"])
    for tc in testcases
}

covered = all_apis & tested_apis
uncovered = all_apis - tested_apis
unknown = tested_apis - all_apis

total = len(all_apis)
coverage = len(covered) / total * 100 if total else 0

# Kiem tra ket qua co khop bo test case
expected_cases = sorted(
    (tc["id"], tc["method"], tc["path"], tc["expectedStatus"])
    for tc in testcases
)

actual_cases = sorted(
    (r["id"], r["method"], r["path"], r["expectedStatus"])
    for r in results["results"]
)

if expected_cases != actual_cases:
    raise ValueError("Hay chay lai runner.py truoc khi tao bao cao")

# Hien thi ket qua
print("=== API COVERAGE REPORT - FR-06 ===")
print(f"Total APIs: {total}")
print(f"Covered APIs: {len(covered)}")
print(f"Uncovered APIs: {len(uncovered)}")
print(f"Coverage: {coverage:.2f}%")
print(f"Total test cases: {results['total']}")
print(f"Passed: {results['passed']}")
print(f"Failed: {results['failed']}")

# Tao bao cao Markdown
lines = [
    "# BAO CAO DO PHU API - FR-06",
    "",
    f"- Thoi gian chay: {results.get('runAt', '')}",
    f"- Tong so API: {total}",
    f"- API da co ca kiem thu: {len(covered)}",
    f"- API chua co ca kiem thu: {len(uncovered)}",
    f"- Do phu API: {coverage:.2f}%",
    f"- Tong so ca kiem thu: {results['total']}",
    f"- PASS: {results['passed']}",
    f"- FAIL: {results['failed']}",
    "",
    "## Chi tiet do phu",
    "",
    "| Method | API | Coverage |",
    "|---|---|---|"
]

for method, path in sorted(all_apis):
    status = "COVERED" if (method, path) in covered else "UNCOVERED"
    lines.append(f"| {method} | {path} | {status} |")

lines.extend(["", "## API chua duoc bao phu", ""])

if uncovered:
    for method, path in sorted(uncovered):
        lines.append(f"- {method} {path}")
else:
    lines.append("Khong co.")

lines.extend(["", "## API khong khop dac ta", ""])

for method, path in sorted(unknown):
    lines.append(f"- {method} {path}")

if not unknown:
    lines.append("Khong co.")

lines.extend([
    "",
    "## Ket qua thuc thi",
    "",
    "| ID | Expected | Actual | Result |",
    "|---|---|---|---|"
])

for r in results["results"]:
    lines.append(
        f"| {r['id']} | {r['expectedStatus']} | "
        f"{r['actualStatus']} | {r['result']} |"
    )

REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

report_content = "\n".join(lines)
report_content = mask_token(report_content)

REPORT_FILE.write_text(report_content, encoding="utf-8")

print(f"Report saved: {REPORT_FILE}")
