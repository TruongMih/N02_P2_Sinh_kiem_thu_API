
import json
import re
import yaml
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

OPENAPI_FILE = BASE_DIR / "sample_data/openapi.yaml"
TESTCASE_FILE = BASE_DIR / "reports/generated/testcases.json"

MAVEN_DIR = Path(r"D:\hemis-platform")

REPORT_FILE = (
    BASE_DIR / "evidence/FR-07/bao_cao_doi_chieu.md"
)

# 1. Doc dac ta OpenAPI
with open(OPENAPI_FILE, encoding="utf-8") as f:
    spec = yaml.safe_load(f)

all_paths = set(spec["paths"].keys())

# 2. Doc test case cua cong cu moi
with open(TESTCASE_FILE, encoding="utf-8") as f:
    testcases = json.load(f)["testCases"]

new_paths = {
    tc["path"] for tc in testcases
}

# 3. Chuan hoa tham so duong dan
def match_path(template, actual):
    actual = actual.split("?")[0]

    pattern = re.escape(template)

    pattern = re.sub(
        r"\\\{[^{}]+\\\}",
        r"[^/]+",
        pattern
    )

    return re.fullmatch(pattern, actual) is not None


# 4. Quet ma nguon test Maven
maven_paths = set()
test_files = []
matched_sources = []

if MAVEN_DIR.is_dir():
    test_files = [
        file for file in MAVEN_DIR.rglob("*.java")
        if "/src/test/" in file.as_posix()
    ]

for file in test_files:
    content = file.read_text(
        encoding="utf-8",
        errors="replace"
    )

    uris = re.findall(
        r'"(/api/[^"\s]+)"',
        content
    )

    for uri in uris:
        for path in all_paths:
            if match_path(path, uri):
                maven_paths.add(path)

                matched_sources.append(
                    (path, file.relative_to(MAVEN_DIR))
                )

# 5. Tinh do phu
total = len(all_paths)

new_covered = all_paths & new_paths
new_count = len(new_covered)

new_percent = (
    new_count / total * 100 if total else 0
)

maven_available = bool(test_files)

if maven_available:
    maven_count = len(maven_paths)

    maven_percent = (
        maven_count / total * 100 if total else 0
    )

    maven_count_text = str(maven_count)
    maven_percent_text = f"{maven_percent:.2f}%"
else:
    maven_count_text = "N/A"
    maven_percent_text = "N/A"

# 6. Hien thi ket qua
print("=== MAVEN COMPARISON - FR-07 ===")
print(f"Total API paths: {total}")
print(f"Java test files: {len(test_files)}")
print(f"Maven covered: {maven_count_text}")
print(f"Maven coverage: {maven_percent_text}")
print(f"New tool covered: {new_count}")
print(f"New tool coverage: {new_percent:.2f}%")

if not maven_available:
    print("WARNING: Maven test source unavailable.")

# 7. Tao bao cao Markdown
lines = [
    "# BÁO CÁO ĐỐI CHIẾU MAVEN - FR-07",
    "",
    f"- Thời gian: {datetime.now().isoformat()}",
    f"- Tổng đường dẫn API: {total}",
    f"- Số file test Java: {len(test_files)}",
    f"- Maven đã phủ: {maven_count_text}",
    f"- Độ phủ Maven: {maven_percent_text}",
    f"- Công cụ mới đã phủ: {new_count}",
    f"- Độ phủ công cụ mới: {new_percent:.2f}%",
    "",
    "## Bảng so sánh",
    "",
    "| Đường dẫn | Maven | Công cụ mới |",
    "|---|---|---|"
]

for path in sorted(all_paths):
    if not maven_available:
        maven_status = "N/A"
    else:
        maven_status = (
            "Có" if path in maven_paths
            else "Chưa phát hiện"
        )

    new_status = (
        "Có" if path in new_covered
        else "Không"
    )

    lines.append(
        f"| {path} | {maven_status} | {new_status} |"
    )

lines.extend([
    "",
    "## Nguồn đối chiếu",
    ""
])

for path, file in sorted(set(matched_sources)):
    lines.append(f"- {path}: `{file}`")

lines.extend([
    "",
    "## Phương pháp và hạn chế",
    "",
    "- Đếm đường dẫn duy nhất trong OpenAPI.",
    "- Quét chuỗi URI trong mã test Java.",
    "- Chuẩn hóa tham số đường dẫn.",
    "- Chưa phân tích URI ghép động hoặc biến.",
    "- Kết quả quét tĩnh cần rà soát thủ công.",
    "- Không thực thi Maven.",
    "- Không gọi API HEMIS thật.",
    "- Độ phủ không đồng nghĩa với tỷ lệ PASS."
])

if not maven_available:
    lines.extend([
        "",
        "## Trạng thái",
        "",
        "Chưa có mã nguồn test Maven để đối chiếu.",
        "Chưa đủ dữ liệu nghiệm thu FR-07."
    ])

REPORT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

REPORT_FILE.write_text(
    "\n".join(lines),
    encoding="utf-8"
)

print(f"Report saved: {REPORT_FILE}")
