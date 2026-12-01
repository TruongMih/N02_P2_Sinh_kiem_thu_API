
from pathlib import Path
from urllib.parse import urlsplit
import ipaddress
import yaml


BASE_DIR = Path(__file__).resolve().parent
ALLOWLIST_FILE = BASE_DIR / "sample_data" / "allowlist.yaml"


def load_allowlist():
    """Đọc danh sách hostname được phép từ YAML."""
    with open(ALLOWLIST_FILE, "r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError("File allowlist không hợp lệ")

    hosts = data.get("hosts")

    if not isinstance(hosts, list) or not hosts:
        raise ValueError("Thiếu danh sách hosts trong allowlist")

    if not all(isinstance(host, str) and host.strip() for host in hosts):
        raise ValueError("Danh sách hosts chứa giá trị không hợp lệ")

    return {host.strip().lower() for host in hosts}


def guard(url):
    """Chỉ cho phép URL HTTP(S) thuộc allowlist."""
    if not isinstance(url, str):
        raise ValueError("URL phải là chuỗi")

    url = url.strip()

    try:
        parsed = urlsplit(url)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        raise ValueError("URL không hợp lệ") from None

    if (
        parsed.scheme not in {"http", "https"}
        or not hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.path.startswith("//")
        or any(char.isspace() for char in url)
    ):
        raise ValueError("URL không hợp lệ")

    allowed_hosts = load_allowlist()

    hostname = hostname.lower().rstrip(".")

    if hostname not in allowed_hosts:
        raise PermissionError(
            f"Từ chối: {hostname} không thuộc danh sách lab"
        )

    return url


if __name__ == "__main__":
    print("Kiểm tra FR-04")

    test_url = "http://localhost:8089"
    print("URL:", guard(test_url))
