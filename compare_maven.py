import json
import re
import yaml
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
OPENAPI_FILE = BASE_DIR / "sample_data" / "openapi.yaml"
TESTCASE_FILE = BASE_DIR / "reports" / "generated" / "testcases.json"
MAVEN_DIR = BASE_DIR / "maven_baseline"
JAVA_DIR = MAVEN_DIR / "src" / "test" / "java"
REPORT_FILE = BASE_DIR / "evidence" / "FR-07" / "bao_cao_doi_chieu.md"

HTTP_METHODS = {"get", "post", "put", "patch", "delete", "options", "head"}

def normalize_path(path):
    return path.split("?")[0].rstrip("/") or "/"

def load_openapi():
    with OPENAPI_FILE.open(encoding="utf-8") as f:
        spec = yaml.safe_load(f)

    operations = set()
    for path, methods in spec.get("paths", {}).items():
        for method in methods:
            if method.lower() in HTTP_METHODS:
                operations.add((method.upper(), path))
    return operations

def load_testcases():
    with TESTCASE_FILE.open(encoding="utf-8") as f:
        return json.load(f).get("testCases", [])

def scan_maven_inventory():
    inventory = set()
    files = []

    pattern = re.compile(
        r'new ApiEndpoint\(\s*"([A-Z]+)"\s*,\s*"([^"]+)"\s*\)'
    )

    if JAVA_DIR.exists():
        for file in JAVA_DIR.rglob("*.java"):
            content = file.read_text(encoding="utf-8-sig", errors="replace")
            matches = pattern.findall(content)

            if matches:
                files.append(file.relative_to(MAVEN_DIR).as_posix())
                inventory.update(matches)

    return inventory, files

def matches(operation, candidate):
    method, path = operation
    candidate_method, candidate_path = candidate
    return (
        method.upper() == candidate_method.upper()
        and normalize_path(path) == normalize_path(candidate_path)
    )

def main():
    operations = load_openapi()
    testcases = load_testcases()
    inventory, java_files = scan_maven_inventory()

    generated = {
        (tc.get("method", "").upper(), tc.get("path", ""))
        for tc in testcases
        if tc.get("method") and tc.get("path")
    }

    total_paths = len({path for _, path in operations})

    generated_paths = {
        path for method, path in operations
        if any(matches((method, path), item) for item in generated)
    }

    maven_paths = {
        path for method, path in operations
        if any(matches((method, path), item) for item in inventory)
    }

    generated_percent = (
        len(generated_paths) / total_paths * 100 if total_paths else 0
    )
    maven_percent = (
        len(maven_paths) / total_paths * 100 if total_paths else 0
    )

    lines = [
        "# BÁO CÁO ĐỐI CHIẾU MAVEN - FR-07",
        "",
        f"- Thời gian tạo: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
        f"- Tổng đường dẫn API trong OpenAPI: {total_paths}",
        f"- Tổng test case do công cụ sinh: {len(testcases)}",
        f"- Số file Java có khai báo baseline: {len(java_files)}",
        f"- Số API trong Maven baseline inventory: {len(inventory)}",
        f"- Số đường dẫn đối chiếu được với Maven baseline: {len(maven_paths)}",
        f"- Tỷ lệ đối chiếu Maven baseline: {maven_percent:.2f}%",
        f"- Số đường dẫn được test sinh bao phủ: {len(generated_paths)}",
        f"- Tỷ lệ bao phủ đường dẫn của test sinh: {generated_percent:.2f}%",
        "",
        "## 1. Bảng đối chiếu",
        "",
        "| Method | Đường dẫn API | Test sinh | Maven baseline inventory |",
        "|---|---|---|---|",
    ]

    for method, path in sorted(operations):
        generated_found = any(
            matches((method, path), item) for item in generated
        )
        maven_found = any(
            matches((method, path), item) for item in inventory
        )

        lines.append(
            f"| {method} | `{path}` | "
            f"{'Có' if generated_found else 'Không'} | "
            f"{'Có khai báo' if maven_found else 'Chưa khai báo'} |"
        )

    lines.extend([
        "",
        "## 2. Thống kê test case theo API",
        "",
        "| Method | Đường dẫn | Số test case | Expected status |",
        "|---|---|---:|---|",
    ])

    for method, path in sorted(operations):
        cases = [
            tc for tc in testcases
            if matches(
                (method, path),
                (tc.get("method", ""), tc.get("path", ""))
            )
        ]
        statuses = sorted({
            str(tc.get("expectedStatus", ""))
            for tc in cases
        })

        lines.append(
            f"| {method} | `{path}` | {len(cases)} | "
            f"{', '.join(statuses) if statuses else 'Chưa có'} |"
        )

    lines.extend([
        "",
        "## 3. Nguồn Maven baseline",
        "",
    ])

    if java_files:
        lines.extend(f"- `{name}`" for name in java_files)
    else:
        lines.append("- Không tìm thấy file Java có khai báo baseline.")

    lines.extend([
        "",
        "## 4. Phương pháp và giới hạn",
        "",
        "- Đọc danh sách API từ OpenAPI.",
        "- Đọc method, path và expectedStatus từ testcases.json.",
        "- Quét khai báo ApiEndpoint trong mã Java thuộc Maven baseline.",
        "- So sánh method và path giữa các nguồn dữ liệu.",
        "- Maven baseline do nhóm tự xây dựng, không phải bộ test Maven gốc của HEMIS.",
        "- ApiCoverageTest hiện kiểm tra cấu trúc danh sách API, không gọi API thật.",
        "- Vì vậy, Maven baseline inventory chỉ phản ánh API được khai báo, không chứng minh API đã được kiểm thử thực tế.",
        "- Tỷ lệ bao phủ đường dẫn không đồng nghĩa với tỷ lệ test PASS.",
        "",
        "## 5. Kết luận",
        "",
        f"Công cụ sinh tạo {len(testcases)} test case cho {total_paths} đường dẫn API.",
        f"Có {len(generated_paths)}/{total_paths} đường dẫn được test sinh bao phủ ({generated_percent:.2f}%).",
        f"Maven baseline có {len(inventory)} khai báo method/path, đối chiếu được {len(maven_paths)}/{total_paths} đường dẫn.",
        "Kết quả này là đối chiếu trên bộ dữ liệu hiện có, không phải kết quả kiểm thử API HEMIS thực tế.",
        "",
    ])

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")

    print("FR-07 comparison completed.")
    print(f"OpenAPI paths: {total_paths}")
    print(f"Generated test cases: {len(testcases)}")
    print(f"Java baseline files: {len(java_files)}")
    print(f"Maven baseline paths matched: {len(maven_paths)}/{total_paths}")
    print(f"Generated path coverage: {generated_percent:.2f}%")
    print(f"Report: {REPORT_FILE}")

if __name__ == "__main__":
    main()