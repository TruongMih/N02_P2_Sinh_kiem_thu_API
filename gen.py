
import argparse
import json
import urllib.request

from pathlib import Path
from prance import ResolvingParser
from copy import deepcopy
from guard import guard
from jsonschema import validate, ValidationError

HTTP_METHODS = {
    "get", "post", "put", "patch",
    "delete", "head", "options", "trace"
}

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5-coder:1.5b"
LAB_TOKEN = "LABTOKEN123"
llm_rejected_count = 0

    # Hàm lấy mã HTTP thành công
def get_success_status(responses):
    """Lấy mã HTTP 2xx nhỏ nhất từ OpenAPI."""
    if not isinstance(responses, dict):
        raise ValueError("responses không hợp lệ")

    success_codes = []

    for code in responses.keys():
        code = str(code)

        if code.isdigit():
            status = int(code)

            if 200 <= status <= 299:
                success_codes.append(status)

    if not success_codes:
        raise ValueError(
            "API không khai báo mã HTTP 2xx cụ thể"
        )

    return min(success_codes)

    # Kết nối Ollama
def call_llm(prompt):
    guard(OLLAMA_URL)

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "format": "json",
        "stream": False
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    return json.loads(result["response"])

   # FR-02: Sinh ca dương
def generate_positive_input(method, path, operation, parameters=None):
    global llm_rejected_count
    request_body = operation.get("requestBody", {})

    content = request_body.get("content", {}).get(
        "application/json", {}
    )

    schema = content.get("schema", {})

    example = content.get("example", schema.get("example"))
    examples = content.get("examples", {})
    output_example = {
        "headers": {},
        "pathParams": {},
        "queryParams": {},
        "body": example if example is not None else (
            {} if schema else None
        )
    }   

    if parameters is None:
        parameters = operation.get("parameters", [])

    prompt = f"""
Generate valid test input for this lab API.

Method: {method}
Path: {path}

Request body schema:
{json.dumps(schema, ensure_ascii=False)}

Example:
{json.dumps(example, ensure_ascii=False)}

Examples:
{json.dumps(examples, ensure_ascii=False)}

Parameters:
{json.dumps(parameters, ensure_ascii=False)}

Return ONLY a JSON object with this structure:

{json.dumps(output_example, ensure_ascii=False)}

Rules:
- Follow the provided schema.
- Include all required fields and parameters.
- Respect data types and enum values.
- Use examples when provided.
- Use null body when there is no request body.
- Use only fictional test data.
- Do not generate real credentials.
- Strictly follow all regex patterns defined in the schema.
- Respect minLength, maxLength, enum and numeric constraints.
- Prefer provided example values when they satisfy the schema.
- If a request body schema exists, body must not be null.
- Use the provided body example when it satisfies the schema.
- Do not omit the body field.
"""

    max_attempts = 3
    current_prompt = prompt

    for attempt in range(max_attempts):

        data = call_llm(current_prompt)

        try:
            result = {
                "headers": data.get("headers", {}),
                "pathParams": data.get("pathParams", {}),
                "queryParams": data.get("queryParams", {}),
                "body": data.get("body")
            }

            if schema:
                validate(
                    instance=result["body"],
                    schema=schema
                )

            if not is_valid_body_fields(result["body"], schema):
                raise ValueError("Body contains unknown fields")

            for param in parameters:
                location = {
                    "path": "pathParams",
                    "query": "queryParams",
                    "header": "headers"
                }.get(param["in"])

                if location:
                    values = result[location]
                    name = param["name"]

                    if param.get("required") and name not in values:
                        raise ValueError(
                            f"Missing required parameter: {name}"
                        )

                    if name in values:
                        validate(
                            values[name],
                            param.get("schema", {})
                        )

            return result

        except (ValidationError, ValueError) as error:
            llm_rejected_count += 1

            message = (
                error.message
                if isinstance(error, ValidationError)
                else str(error)
            )

            print(
                f"LLM attempt {attempt + 1}/{max_attempts}: REJECTED"
            )
            print(f"Reason: {message}")
            current_prompt = prompt + f"""

Your previous response was invalid.

Validation error:
{message}

Correct the invalid data.
Follow the schema and provided examples.
Return only valid JSON.
"""

    raise ValueError(
        f"LLM failed to generate valid input for {method} {path}"
    )

    result = {
        "headers": data.get("headers", {}),
        "pathParams": data.get("pathParams", {}),
        "queryParams": data.get("queryParams", {}),
        "body": data.get("body")
    }

    if schema:
        validate(instance=result["body"], schema=schema)

    for param in parameters:
        location = {
            "path": "pathParams",
            "query": "queryParams",
            "header": "headers"
        }.get(param["in"])

        if location:
            values = result[location]
            name = param["name"]

            if param.get("required") and name not in values:
                raise ValueError(f"Missing required parameter: {name}")

            if name in values:
                validate(values[name], param.get("schema", {}))

    return result

    #   xác thực Bearer
def apply_authentication(data, operation, specification):
    security = operation.get(
        "security",
        specification.get("security", [])
    )

    requires_bearer = any(
        "bearerAuth" in item
        for item in security
    )

    headers = data.setdefault("headers", {})

    for name in list(headers):
        if name.lower() == "authorization":
            del headers[name]

    if requires_bearer:
        headers["Authorization"] = f"Bearer {LAB_TOKEN}"

    return data

    # FR-03: Thiếu xác thực
def generate_missing_auth(positive_case, operation):
    responses = operation.get("responses", {})

    expected_status = next(
        (int(code) for code in ("401", "403")
         if code in responses),
        None
    )

    if expected_status is None:
        raise ValueError("OpenAPI does not define 401 or 403")

    negative_case = deepcopy(positive_case)

    headers = negative_case["input"]["headers"]

    for name in list(headers):
        if name.lower() == "authorization":
            del headers[name]

    negative_case["expectedStatus"] = expected_status
    negative_case["edited_by_human"] = False

    return negative_case

    # FR-03: Thiếu trường xác thực
def generate_missing_required(positive_case, operation):
    content = operation.get("requestBody", {}).get(
        "content", {}
    ).get("application/json", {})

    schema = content.get("schema", {})
    required_fields = schema.get("required", [])

    if not required_fields:
        return None

    if "400" not in operation.get("responses", {}):
        raise ValueError("OpenAPI does not define 400")

    negative_case = deepcopy(positive_case)

    field = required_fields[0]

    negative_case["input"]["body"].pop(field)

    negative_case["expectedStatus"] = 400
    negative_case["edited_by_human"] = False

    return negative_case

# Bộ lọc ngăn LLM bịa đường dẫn và phương thức HTTP
def is_valid_endpoint(case, specification):
    paths = specification.get("paths", {})

    path = case["path"]
    method = case["method"].lower()

    if path not in paths:
        return False

    if method not in paths[path]:
        return False

    return True

    # Bộ lọc trường ngoài đặc tả
def is_valid_body_fields(body, schema):
    if isinstance(body, dict):
        properties = schema.get("properties", {})

        for field, value in body.items():
            if field not in properties:
                return False

            if not is_valid_body_fields(value, properties[field]):
                return False

    elif isinstance(body, list):
        item_schema = schema.get("items", {})

        for item in body:
            if not is_valid_body_fields(item, item_schema):
                return False

    return True

    # Lọc hậu kỳ và đếm số ca bị loại
def filter_testcases(testcases, specification):
    valid_cases = []
    rejected_count = 0

    for case in testcases:
        # Kiểm tra method và path
        if not is_valid_endpoint(case, specification):
            rejected_count += 1
            continue

        path = case["path"]
        method = case["method"].lower()

        operation = specification["paths"][path][method]

        # Lấy schema từ OpenAPI
        schema = operation.get("requestBody", {}).get(
            "content", {}
        ).get("application/json", {}).get("schema", {})

        body = case["input"].get("body")

        # Kiểm tra trường ngoài đặc tả
        if body is not None:
            if not is_valid_body_fields(body, schema):
                rejected_count += 1
                continue

        valid_cases.append(case)

    print("Tong so ca:", len(testcases))
    print("So ca hop le:", len(valid_cases))
    print("So ca bi loai:", rejected_count)

    return valid_cases

    # Hàm sinh ca kiểm thử tổng thể
def generate_testcases(openapi_file):
    """Đọc OpenAPI và sinh ca dương bằng LLM."""

    global llm_rejected_count
    llm_rejected_count = 0

    parser = ResolvingParser(str(openapi_file))
    spec = parser.specification

    version = str(spec.get("openapi", ""))

    if not version.startswith("3."):
        raise ValueError("Chỉ hỗ trợ OpenAPI 3.x")

    paths = spec.get("paths")

    if not isinstance(paths, dict):
        raise ValueError("Trường paths không hợp lệ")

    testcases = []

    for path, path_info in paths.items():
        if not isinstance(path_info, dict):
            continue

        for method, operation in path_info.items():
            if method.lower() not in HTTP_METHODS:
                continue

            if not isinstance(operation, dict):
                raise ValueError(
                    f"API {method.upper()} {path} không hợp lệ"
                )

            expected_status = get_success_status(
                operation.get("responses", {})
            )

            print(f"Dang sinh ca duong: {method.upper()} {path}")

            # FR-02: Lấy parameters từ OpenAPI
            parameters = {
                (p["in"], p["name"]): p
                for p in path_info.get("parameters", [])
            }

            for p in operation.get("parameters", []):
                parameters[(p["in"], p["name"])] = p

            # FR-02: LLM sinh dữ liệu đầu vào
            positive_input = generate_positive_input(
                method.upper(),
                path,
                operation,
                list(parameters.values())
            )

            # Bổ sung xác thực Bearer
            positive_input = apply_authentication(
                positive_input,
                operation,
                spec
            )

            testcase = {
                "id": f"TC_{len(testcases) + 1:03d}",
                "method": method.upper(),
                "path": path,
                "input": positive_input,
                "expectedStatus": expected_status,
                "edited_by_human": False
            }

            testcases.append(testcase)
            
            # FR-03: Ca am thieu xac thuc
            missing_auth = generate_missing_auth(
                testcase,
                operation
            )

            missing_auth["id"] = (
                f"TC_{len(testcases) + 1:03d}"
            )

            testcases.append(missing_auth)

            # FR-03: Ca am thieu truong bat buoc
            missing_required = generate_missing_required(
                testcase,
                operation
            )

            if missing_required is not None:
                missing_required["id"] = (
                    f"TC_{len(testcases) + 1:03d}"
                )

            testcases.append(missing_required)

    # Lọc hậu kỳ
    testcases = filter_testcases(testcases, spec)
    print("So luot sinh LLM bi tu choi:", llm_rejected_count)
    return {"testCases": testcases}

    # phân biệt ca dương, ca thiếu xác thực và ca thiếu trường dựa trên cấu trúc đầu vào
def get_testcase_key(testcase):
    data = testcase["input"]
    headers = data.get("headers", {})

    has_auth = any(
        name.lower() == "authorization"
        for name in headers
    )

    body = data.get("body")

    body_fields = (
        tuple(sorted(body.keys()))
        if isinstance(body, dict)
        else None
    )

    return (
        testcase["method"].upper(),
        testcase["path"],
        has_auth,
        body_fields
    )

def main():
    cli = argparse.ArgumentParser(
        description="Tạo khung ca kiểm thử từ OpenAPI"
    )

    cli.add_argument(
        "--spec",
        required=True,
        help="Đường dẫn tệp OpenAPI"
    )

    cli.add_argument(
        "--out-dir",
        required=True,
        help="Thư mục lưu kết quả"
    )

    args = cli.parse_args()

    try:
        spec_file = Path(args.spec)
        output_dir = Path(args.out_dir)

        if not spec_file.is_file():
            raise FileNotFoundError(
                f"Không tìm thấy OpenAPI: {spec_file}"
            )

        # Không ghi đè dữ liệu cũ.
        output_file = output_dir / "testcases.json"

        result = generate_testcases(spec_file)

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        # Đọc các ca kiểm thử đã tồn tại
                # FR-08: Doc cac ca kiem thu da ton tai
        if output_file.exists():
            with output_file.open(
                "r", encoding="utf-8"
            ) as file:
                old_data = json.load(file)

            old_testcases = old_data["testCases"]

            # Giu nguyen cac ca da sua tay
            preserved_cases = [
                tc for tc in old_testcases
                if tc.get("edited_by_human") is True
            ]

            final_testcases = preserved_cases.copy()

            existing_keys = {
                get_testcase_key(tc)
                for tc in preserved_cases
            }

            existing_ids = {
                tc["id"]
                for tc in preserved_cases
            }

            # Bo sung cac ca moi
            for testcase in result["testCases"]:
                key = get_testcase_key(testcase)

                if key in existing_keys:
                    continue

                next_id = 1

                while f"TC_{next_id:03d}" in existing_ids:
                    next_id += 1

                testcase["id"] = f"TC_{next_id:03d}"

                final_testcases.append(testcase)

                existing_keys.add(key)
                existing_ids.add(testcase["id"])

            result["testCases"] = final_testcases

            print("So ca da sua tay duoc giu:",
                  len(preserved_cases))

        # Ghi bộ ca sau khi đã giữ các ca cũ
        with output_file.open(
            "w", encoding="utf-8"
        ) as file:
            json.dump(
                result,
                file,
                ensure_ascii=False,
                indent=4
            )

        print("Tạo ca kiểm thử thành công!")
        print(f"Số ca: {len(result['testCases'])}")
        print(f"File kết quả: {output_file}")

    except Exception as error:
        print(f"LỖI: {error}")
        raise SystemExit(1)
    
if __name__ == "__main__":
    main()
 