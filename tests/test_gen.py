import json
from pathlib import Path
from prance import ResolvingParser
from gen import get_success_status

BASE_DIR = Path(__file__).resolve().parent.parent
TESTCASE_FILE = BASE_DIR / "reports" / "generated" / "testcases.json"

REQUIRED_FIELDS = {
    "id",
    "method",
    "path",
    "input",
    "expectedStatus",
    "edited_by_human"
}

INPUT_FIELDS = {
    "headers",
    "pathParams",
    "queryParams",
    "body"
}


def main():
    with TESTCASE_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert isinstance(data, dict), "JSON phải là object"
    assert "testCases" in data, "Thiếu testCases"

    testcases = data["testCases"]

    assert isinstance(testcases, list), "testCases phải là list"
    assert len(testcases) == 3, "Phải có đúng 3 ca mẫu"

    ids = []

    for testcase in testcases:
        assert isinstance(testcase, dict)

        missing = REQUIRED_FIELDS - set(testcase.keys())

        assert not missing, f"Thiếu trường: {missing}"

        assert isinstance(testcase["id"], str)
        assert isinstance(testcase["method"], str)
        assert isinstance(testcase["path"], str)
        assert isinstance(testcase["expectedStatus"], int)
        assert isinstance(testcase["edited_by_human"], bool)

        input_data = testcase["input"]
        assert isinstance(input_data, dict)

        missing_input = INPUT_FIELDS - set(input_data.keys())
        assert not missing_input, (
            f"Thiếu trường input: {missing_input}"
        )

        assert isinstance(input_data["headers"], dict)
        assert isinstance(input_data["pathParams"], dict)
        assert isinstance(input_data["queryParams"], dict)

        ids.append(testcase["id"])

    assert len(ids) == len(set(ids)), "Mã ca bị trùng"

    print("TC-GEN-02: PASS - Đủ trường DR-02")
    print("TC-GEN-05: PASS - Mã ca không trùng")


if __name__ == "__main__":
    main()
