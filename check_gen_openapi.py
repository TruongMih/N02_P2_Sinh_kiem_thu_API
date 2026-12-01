
import json
from pathlib import Path
from prance import ResolvingParser

BASE_DIR = Path(__file__).resolve().parent

OPENAPI_FILE = BASE_DIR / "sample_data" / "openapi.yaml"
TESTCASES_FILE = BASE_DIR / "reports" / "generated" / "testcases.json"

HTTP_METHODS = {
    "get", "post", "put", "patch",
    "delete", "head", "options", "trace"
}


def load_expected_apis():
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

            expected[key] = {
                str(code)
                for code in operation.get("responses", {})
            }

    return expected


def main():
    expected = load_expected_apis()

    with TESTCASES_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    testcases = data["testCases"]

    actual = set()

    # TC-GEN-03: Kiểm tra method và path
    for testcase in testcases:
        key = (
            testcase["method"],
            testcase["path"]
        )

        assert key in expected, (
            f"API không tồn tại trong OpenAPI: {key}"
        )

        actual.add(key)

    assert actual == set(expected.keys()), (
        "Method/path không khớp OpenAPI"
    )

    print(
        f"TC-GEN-03: PASS - {len(actual)} method/path khớp OpenAPI"
    )

    # TC-GEN-04: Kiểm tra HTTP kỳ vọng
    for testcase in testcases:
        key = (
            testcase["method"],
            testcase["path"]
        )

        status = str(testcase["expectedStatus"])

        assert status in expected[key], (
            f"{testcase['id']}: HTTP {status} "
            f"không được khai báo trong OpenAPI"
        )

    print(
        "TC-GEN-04: PASS - HTTP kỳ vọng khớp OpenAPI"
    )


if __name__ == "__main__":
    main()
