from pathlib import Path
import json
import os
import subprocess
import sys
from typing import Any

import yaml
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

PROJECT_ROOT = Path(__file__).resolve().parent
RUNTIME_DIR = PROJECT_ROOT / "runtime"
REPORTS_DIR = PROJECT_ROOT / "reports"
GENERATED_DIR = REPORTS_DIR / "generated"
RESULTS_DIR = REPORTS_DIR / "results"
OPENAPI_PATH = RUNTIME_DIR / "openapi.yaml"
TESTCASES_PATH = GENERATED_DIR / "testcases.json"
RESULTS_PATH = RESULTS_DIR / "results.json"

app = FastAPI(title="P2 API Testing Tool", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def read_json(path: Path, default: Any = None):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default

def run_script(script: str, args: list[str] | None = None, timeout: int = 600):
    script_path = PROJECT_ROOT / script
    if not script_path.exists():
        raise HTTPException(404, f"Không tìm thấy {script} trong thư mục dự án.")
    command = [sys.executable, str(script_path), *(args or [])]
    env = os.environ.copy()
    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env,
    )
    return {
        "command": " ".join(command),
        "return_code": completed.returncode,
        "stdout": completed.stdout[-12000:],
        "stderr": completed.stderr[-12000:],
        "success": completed.returncode == 0,
    }

def load_spec():
    if not OPENAPI_PATH.exists():
        sample = PROJECT_ROOT / "sample_data" / "openapi.yaml"
        if not sample.exists():
            raise HTTPException(404, "Chưa có OpenAPI. Hãy tải file YAML/JSON lên trước.")
        path = sample
    else:
        path = OPENAPI_PATH
    try:
        content = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise HTTPException(400, f"Không đọc được OpenAPI: {exc}")
    if not isinstance(content, dict):
        raise HTTPException(400, "Nội dung OpenAPI không phải object hợp lệ.")
    return content, path

def extract_apis(spec: dict):
    paths = spec.get("paths", {}) or {}
    apis = []
    methods = {"get", "post", "put", "patch", "delete", "options", "head", "trace"}
    for path, item in paths.items():
        if not isinstance(item, dict):
            continue
        for method, operation in item.items():
            if method.lower() in methods and isinstance(operation, dict):
                apis.append({
                    "method": method.upper(),
                    "path": path,
                    "operationId": operation.get("operationId", ""),
                    "summary": operation.get("summary", ""),
                })
    return apis

@app.get("/api/health")
def health():
    return {"ok": True, "project_root": str(PROJECT_ROOT)}

@app.get("/api/dashboard")
def dashboard():
    spec = None
    apis = []
    spec_error = None
    try:
        spec, _ = load_spec()
        apis = extract_apis(spec)
    except HTTPException as exc:
        spec_error = str(exc.detail)

    cases_doc = read_json(TESTCASES_PATH, {}) or {}
    cases = cases_doc.get("testCases", []) if isinstance(cases_doc, dict) else []
    result_doc = read_json(RESULTS_PATH, {}) or {}
    result_list = result_doc.get("results", []) if isinstance(result_doc, dict) else []
    passed = sum(1 for x in result_list if str(x.get("result", "")).upper() == "PASS")
    failed = sum(1 for x in result_list if str(x.get("result", "")).upper() == "FAIL")
    covered_paths = {x.get("path") for x in cases if x.get("path")}
    covered = sum(1 for api in apis if api["path"] in covered_paths)
    return {
        "api_count": len(apis),
        "testcase_count": len(cases),
        "result_count": len(result_list),
        "passed": passed,
        "failed": failed,
        "coverage": round(covered / len(apis) * 100, 2) if apis else 0,
        "covered_api_count": covered,
        "spec_error": spec_error,
    }

@app.post("/api/openapi/upload")
async def upload_openapi(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".yaml", ".yml", ".json")):
        raise HTTPException(400, "Chỉ hỗ trợ file .yaml, .yml hoặc .json.")
    raw = await file.read()
    if len(raw) > 5 * 1024 * 1024:
        raise HTTPException(413, "File quá lớn (giới hạn 5 MB).")
    try:
        parsed = yaml.safe_load(raw.decode("utf-8-sig"))
    except Exception as exc:
        raise HTTPException(400, f"Không đọc được file: {exc}")
    if not isinstance(parsed, dict) or "openapi" not in parsed or not isinstance(parsed.get("paths"), dict):
        raise HTTPException(400, "File chưa có cấu trúc OpenAPI 3 hợp lệ.")
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    OPENAPI_PATH.write_text(raw.decode("utf-8-sig"), encoding="utf-8")
    return {"message": "Đã tải OpenAPI lên.", "filename": file.filename, "api_count": len(extract_apis(parsed))}

@app.get("/api/openapi")
def get_openapi():
    spec, path = load_spec()
    return {"filename": path.name, "openapi": spec.get("openapi", ""), "info": spec.get("info", {}), "apis": extract_apis(spec)}

@app.get("/api/testcases")
def get_testcases():
    doc = read_json(TESTCASES_PATH)
    if doc is None:
        return {"testCases": []}
    return doc

@app.post("/api/testcases/generate")
def generate_testcases():
    spec_path = OPENAPI_PATH if OPENAPI_PATH.exists() else PROJECT_ROOT / "sample_data" / "openapi.yaml"
    if not spec_path.exists():
        raise HTTPException(404, "Không tìm thấy file OpenAPI.")
    try:
        result = run_script("gen.py", ["--spec", str(spec_path), "--out-dir", str(GENERATED_DIR)], timeout=900)
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Sinh test case quá thời gian chờ.")
    if not result["success"]:
        raise HTTPException(500, result)
    return {"message": "Đã chạy gen.py.", "execution": result, "testcases": read_json(TESTCASES_PATH, {})}

@app.post("/api/execution/run")
def run_tests():
    if not TESTCASES_PATH.exists():
        raise HTTPException(400, "Chưa có test case. Hãy sinh test case trước.")
    try:
        result = run_script("runner.py", timeout=900)
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Chạy kiểm thử quá thời gian chờ.")
    if not result["success"]:
        raise HTTPException(500, result)
    return {"message": "Đã chạy runner.py.", "execution": result, "results": read_json(RESULTS_PATH, {})}

@app.get("/api/results")
def get_results():
    return read_json(RESULTS_PATH, {"results": []})

@app.post("/api/reports/build")
def build_report():
    try:
        result = run_script("report.py", timeout=300)
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Tạo báo cáo quá thời gian chờ.")
    if not result["success"]:
        raise HTTPException(500, result)
    return {"message": "Đã chạy report.py.", "execution": result, "dashboard": dashboard()}

@app.post("/api/reports/compare-maven")
def compare_maven():
    try:
        result = run_script("compare_maven.py", timeout=300)
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Đối chiếu Maven quá thời gian chờ.")
    if not result["success"]:
        raise HTTPException(500, result)
    return {"message": "Đã chạy compare_maven.py.", "execution": result}

@app.get("/api/reports")
def reports():
    return {"dashboard": dashboard(), "results": read_json(RESULTS_PATH, {"results": []})}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api_server:app", host="127.0.0.1", port=8000, reload=True)
