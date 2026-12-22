
import utils.http_session
import utils.transport
import utils.session
from pathlib import Path
from prance import ResolvingParser

BASE_DIR = Path(__file__).resolve().parent
OPENAPI_FILE = BASE_DIR / "sample_data" / "openapi.yaml"

HTTP_METHODS = {
    "get", "post", "put", "patch", "delete"
}


def read_openapi(file_path):
    if not file_path.is_file():
        raise FileNotFoundError(
            f"Not found: {file_path}"
        )

    parser = ResolvingParser(str(file_path))
    spec = parser.specification

    version = str(spec.get("openapi", ""))

    if not version.startswith("3."):
        raise ValueError(
            "Chi ho tro OpenAPI phien ban 3.x"
        )

    paths = spec.get("paths")

    if not isinstance(paths, dict):
        raise ValueError(
            "OpenAPI khong co truong paths hop le"
        )

    result = []

    for path, path_info in paths.items():
        if not isinstance(path_info, dict):
            continue

        for method in path_info:
            if method.lower() in HTTP_METHODS:
                result.append(
                    (method.upper(), path)
                )

    return version, result


def main():
    try:
        version, endpoints = read_openapi(OPENAPI_FILE)

        print(f"OpenAPI version: {version}")
        print(f"Tổng số API: {len(endpoints)}")
        print("-" * 40)

        for method, path in endpoints:
            print(f"{method:<7} {path}")

    except Exception as error:
        print(f"ERROR: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
