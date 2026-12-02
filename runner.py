
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlsplit

import requests
from guard import guard

BASE_DIR = Path(__file__).resolve().parent
BASE_URL = "http://localhost:8089"

TESTCASE_FILE = BASE_DIR / "reports/generated/testcases.json"
RESULT_FILE = BASE_DIR / "reports/results/results.json"


def load_testcases():
    with open(TESTCASE_FILE, encoding="utf-8") as f:
        return json.load(f)["testCases"]


def run_testcase(tc):
    result = {
        "id": tc["id"],
        "method": tc["method"],
        "path": tc["path"],
        "expectedStatus": tc["expectedStatus"],
        "actualStatus": None,
        "result": "FAIL",
        "error": None
    }

    try:
        method = tc["method"].upper()
        path = tc["path"]
        data = tc.get("input") or {}

        for key, value in (data.get("pathParams") or {}).items():
            path = path.replace(
                "{" + key + "}",
                quote(str(value), safe="")
            )

        if "{" in path or "}" in path:
            raise ValueError("Missing path parameter")

        if not path.startswith("/") or path.startswith("//"):
            raise ValueError("Invalid path")

        url = BASE_URL + path
        guard(url)

        target = urlsplit(url)

        if target.scheme != "http" or target.netloc != "localhost:8089":
            raise ValueError("Invalid lab target")

        with requests.Session() as session:
            session.trust_env = False

            response = session.request(
                method=method,
                url=url,
                headers=data.get("headers") or {},
                params=data.get("queryParams") or {},
                json=data.get("body"),
                timeout=10,
                allow_redirects=False
            )

        result["actualStatus"] = response.status_code

        if response.status_code == tc["expectedStatus"]:
            result["result"] = "PASS"
        else:
            result["error"] = "HTTP status mismatch"

    except Exception as e:
        result["error"] = type(e).__name__

    print(
        f'{result["id"]} | '
        f'Expected: {result["expectedStatus"]} | '
        f'Actual: {result["actualStatus"]} | '
        f'{result["result"]}'
    )

    return result


def main():
    print("=== API TEST RUNNER - FR-05 ===")

    guard(BASE_URL)
    testcases = load_testcases()

    results = [run_testcase(tc) for tc in testcases]

    total = len(results)
    passed = sum(r["result"] == "PASS" for r in results)
    failed = total - passed

    report = {
        "runAt": datetime.now().astimezone().isoformat(),
        "baseUrl": BASE_URL,
        "total": total,
        "passed": passed,
        "failed": failed,
        "results": results
    }

    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(RESULT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=4)

    print("\n=== TEST SUMMARY ===")
    print(f"Total: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Saved: {RESULT_FILE}")


if __name__ == "__main__":
    main()
