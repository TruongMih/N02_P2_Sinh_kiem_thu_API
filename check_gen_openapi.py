
import json
from pathlib import Path
from prance import ResolvingParser

from gen import get_success_status


BASE_DIR = Path(__file__).resolve().parent

OPENAPI_FILE = BASE_DIR / "sample_data" / "openapi.yaml"
TESTCASES_FILE = BASE_DIR / "reports" / "generated" / "testcases.json"

HTTP_METHODS = {
    "get", "post", "put", "patch",
    "delete", "head", "options", "trace"
}


def load_expected_apis():
    """Đọc method, path và status trực tiếp từ OpenAPI."""
    parser = ResolvingParser(str(OPENAPI_FILE))
    spec = parser.specification

    expected = {}

    for path, path_info in spec["paths"].items():
        if not isinstance(path_info, dict):
            continue

        for method, operation in path_info.items():
            if method.lower() not in HTTP_METHODS:
                continue

            key = (method.upper(), path)

            expected[key] = get_success_status(
                operation.get("responses", {})
            )

    return expected


def main():
    expected = load_expected_apis()

    with TESTCASES_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    testcases = data["testCases"]

    actual = {}

    for testcase in testcases:
        key = (
            testcase["method"],
            testcase["path"]
        )

        assert key not in actual, (
            f"Trùng method/path: {key}"
        )

        actual[key] = testcase["expectedStatus"]

    assert set(actual.keys()) == set(expected.keys()), (
        "Method/path không khớp OpenAPI"
    )

    print(
        f"TC-GEN-03: PASS - {len(actual)} method/path khớp OpenAPI"
    )

    for key, expected_status in expected.items():
        actual_status = actual[key]

        assert actual_status == expected_status, (
            f"{key}: HTTP {actual_status}, "
            f"kỳ vọng {expected_status}"
        )

    print(
        "TC-GEN-04: PASS - HTTP kỳ vọng khớp OpenAPI"
    )


if __name__ == "__main__":
    main()
