# CÔNG CỤ SINH CA KIỂM THỬ API TỪ ĐẶC TẢ OPENAPI BẰNG MÔ HÌNH NGÔN NGỮ LỚN

## 1. Giới thiệu đề tài

Đề tài xây dựng công cụ hỗ trợ sinh và thực thi ca kiểm thử API từ đặc tả OpenAPI 3 bằng mô hình ngôn ngữ lớn (LLM) chạy nội bộ.

Hệ thống sử dụng Python để xử lý đặc tả OpenAPI, sinh ca kiểm thử, kiểm tra địa chỉ truy cập theo danh sách allowlist, thực thi kiểm thử và tổng hợp kết quả. Mô hình Qwen2.5-Coder được chạy thông qua Ollama trên máy cục bộ, không phụ thuộc vào dịch vụ LLM bên ngoài.

Bên cạnh các chức năng xử lý Backend, nhóm xây dựng giao diện web bằng React và Vite. API trung gian sử dụng FastAPI để kết nối giao diện với các chức năng xử lý hiện có.

Các chức năng chính:
- Đọc và kiểm tra đặc tả OpenAPI.
- Sinh ca kiểm thử dương và ca kiểm thử âm.
- Kiểm tra địa chỉ truy cập bằng cơ chế allowlist.
- Cho phép chỉnh sửa ca kiểm thử thủ công.
- Thực thi ca kiểm thử trên môi trường WireMock.
- Tổng hợp kết quả và báo cáo độ phủ API.
- Đối chiếu kết quả với bộ kiểm thử Maven.
- Cung cấp giao diện web để theo dõi và thao tác với hệ thống.

**Thông tin đề tài:**
- Nhóm thực hiện: Nhóm 02.
- Mã đề tài: P2.
- Tài liệu đặc tả: SRS-TTTN-P2 phiên bản 0.9.
- Tài liệu hướng dẫn: HD-TTTN-P2 phiên bản 1.0.

**Repository:**  
https://github.com/TruongMih/N02_P2_Sinh_kiem_thu_API

## 2. Thành viên và phân công

| Thành viên | Chức năng phụ trách |
|---|---|
| Trương Nhựt Minh | FR-01, FR-02, FR-03, FR-04, FR-08 |
| Nguyễn Ngọc Lương | FR-05, FR-06, FR-07 |

## 3. Công nghệ sử dụng

| Công nghệ | Phiên bản |
|---|---|
| Hệ điều hành | Windows 11 |
| Python | 3.14.10 |
| FastAPI | 0.170.5 |
| Uvicorn | 0.58.0 |
| Node.js | v26.13.1 |
| npm | 11.20.0 |
| React | 18.3.1 |
| Vite | 6.4.6 |
| Git | 2.56.1.windows.1 |
| Docker Engine | 29.10.1 |
| Docker Compose | 5.8.1 |
| WireMock | 3.9.1 |
| Ollama | 0.40.19 |
| Qwen2.5-Coder | 1.5B |
| Prance | 26.7.19.0 |
| OpenAPI Spec Validator | 0.9.0 |
| PyYAML | 6.0.4 |
| JSON Schema | 4.26.0 |
| Requests | 2.34.2 |

## 4. Cấu trúc dự án

| File hoặc thư mục | Chức năng |
|---|---|
| `api_server.py` | Cung cấp API trung gian bằng FastAPI, kết nối giao diện web với Backend. |
| `main.py` | Đọc và kiểm tra đặc tả OpenAPI. |
| `gen.py` | Sinh ca kiểm thử bằng mô hình LLM. |
| `guard.py` | Kiểm tra địa chỉ truy cập theo danh sách allowlist. |
| `runner.py` | Thực thi ca kiểm thử và ghi nhận kết quả. |
| `report.py` | Tổng hợp kết quả và tạo báo cáo độ phủ API. |
| `compare_maven.py` | Đối chiếu độ phủ với bộ kiểm thử Maven. |
| `check_gen_openapi.py` | Kiểm tra ca kiểm thử được sinh với đặc tả OpenAPI. |
| `requirements-api.txt` | Danh sách thư viện Python phục vụ API trung gian. |
| `sample_data/` | Chứa đặc tả OpenAPI và dữ liệu cấu hình mẫu. |
| `templates/` | Chứa khuôn dữ liệu ca kiểm thử. |
| `tests/` | Chứa mã nguồn kiểm thử các chức năng của công cụ. |
| `wiremock/` | Chứa cấu hình Docker và các mapping WireMock. |
| `frontend/` | Chứa mã nguồn giao diện web được xây dựng bằng React và Vite. |
| `frontend/src/pages/` | Chứa năm màn hình Dashboard, OpenAPI, Test Cases, Execution và Reports. |
| `frontend/src/components/` | Chứa các thành phần giao diện dùng chung. |
| `frontend/src/api.js` | Xử lý yêu cầu từ Frontend đến API trung gian. |
| `frontend/src/App.jsx` | Tổ chức giao diện và các màn hình ứng dụng. |
| `frontend/src/style.css` | Khai báo kiểu dáng giao diện web. |
| `reports/generated/` | Lưu các ca kiểm thử được sinh. |
| `reports/results/` | Lưu kết quả thực thi kiểm thử. |
| `docs/` | Chứa tài liệu thiết kế và tài liệu liên quan. |
| `evidence/` | Lưu hình ảnh, nhật ký và minh chứng kiểm thử các yêu cầu FR/NFR. |
| `README.md` | Hướng dẫn cài đặt, cấu hình và sử dụng dự án. |

## 5. Hướng dẫn cài đặt

### 5.1. Yêu cầu môi trường

Trước khi chạy dự án, cần chuẩn bị:
- Python và pip.
- Node.js và npm.
- Git.
- Docker Desktop.
- Ollama và mô hình Qwen2.5-Coder 1.5B.

### 5.2. Tải mã nguồn

Mở Terminal hoặc Git Bash và thực hiện:

```bash
git clone https://github.com/TruongMih/N02_P2_Sinh_kiem_thu_API.git
cd N02_P2_Sinh_kiem_thu_API
```

### 5.3. Tạo môi trường Python

```bash
python -m venv .venv
```

Kích hoạt môi trường ảo trên Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Nếu sử dụng Git Bash:

```bash
source .venv/Scripts/activate
```

Cài đặt thư viện phục vụ Backend:

```bash
python -m pip install prance==26.7.19.0 openapi-spec-validator==0.9.0 PyYAML==6.0.4 jsonschema==4.26.0 requests==2.34.2
```

Cài đặt thư viện phục vụ API trung gian:

```bash
python -m pip install -r requirements-api.txt
```

### 5.4. Cài đặt và chuẩn bị Ollama

Cài đặt Ollama từ trang chủ:

https://ollama.com/

Tải mô hình Qwen2.5-Coder:

```bash
ollama pull qwen2.5-coder:1.5b
```

Kiểm tra mô hình đã được cài đặt:

```bash
ollama list
```

Đảm bảo dịch vụ Ollama đang hoạt động trên máy cục bộ trước khi sử dụng chức năng sinh ca kiểm thử.

### 5.5. Khởi động WireMock

Mở Docker Desktop, sau đó chạy lệnh:

```bash
docker compose -f wiremock/docker-compose.yml up -d
```

Kiểm tra container:

```bash
docker ps
```

Kiểm tra các mapping:

```bash
curl http://localhost:8089/__admin/mappings
```

WireMock hoạt động tại địa chỉ:

```text
http://localhost:8089
```

Đây là môi trường giả lập API phục vụ kiểm thử, không phải API HEMIS thật.

### 5.6. Cài đặt Frontend

Mở Terminal tại thư mục dự án và chuyển vào thư mục Frontend:

```bash
cd frontend
```

Cài đặt các gói cần thiết:

```bash
npm install
```

Sau khi cài đặt hoàn tất, có thể khởi động giao diện bằng lệnh:

```bash
npm run dev
```

## 6. Hướng dẫn sử dụng

Hệ thống hỗ trợ hai cách sử dụng: thông qua giao diện web và thông qua các lệnh Python.

### 6.1. Sử dụng giao diện web

Để sử dụng giao diện web, cần khởi động đầy đủ các thành phần:
- Ollama đang hoạt động.
- WireMock đã được khởi động bằng Docker Compose.
- API trung gian FastAPI đang hoạt động.
- Frontend đã được cài đặt các gói cần thiết.

**Bước 1: Khởi động API trung gian**

Mở một Terminal tại thư mục gốc của dự án và chạy:

```bash
python -m uvicorn api_server:app --host 127.0.0.1 --port 8000 --reload
```

API trung gian hoạt động tại:

```text
http://127.0.0.1:8000
```

Có thể kiểm tra các API và tài liệu tương tác tại:

```text
http://127.0.0.1:8000/docs
```

**Bước 2: Khởi động Frontend**

Mở Terminal thứ hai:

```bash
cd frontend
npm run dev
```

Giao diện web được truy cập tại:

```text
http://localhost:5173
```

**Bước 3: Sử dụng các màn hình**

Giao diện web gồm năm màn hình chính:

| Màn hình | Chức năng |
|---|---|
| Dashboard | Hiển thị tổng quan số lượng API, ca kiểm thử, kết quả PASS/FAIL và độ phủ. |
| OpenAPI | Tải lên và xem thông tin đặc tả OpenAPI. |
| Test Cases | Xem, sinh và quản lý các ca kiểm thử. |
| Execution | Thực thi các ca kiểm thử và theo dõi kết quả. |
| Reports | Xem và tạo báo cáo kết quả, độ phủ và đối chiếu Maven. |

### 6.2. Sử dụng Backend bằng dòng lệnh

Ngoài giao diện web, các chức năng xử lý vẫn có thể được sử dụng trực tiếp thông qua các lệnh Python.

**Đọc đặc tả OpenAPI (FR-01)**

```bash
python main.py
```

Công cụ đọc đặc tả mẫu và liệt kê phương thức, đường dẫn API.

**Sinh ca kiểm thử (FR-02, FR-03)**

```bash
python gen.py --spec sample_data/openapi.yaml --out-dir reports/generated
```

Kết quả được lưu tại:

```text
reports/generated/testcases.json
```

Bộ ca kiểm thử bao gồm ca dương, ca thiếu xác thực và ca thiếu trường bắt buộc.

**Thực thi ca kiểm thử (FR-05)**

```bash
python runner.py
```

Công cụ gửi request đến WireMock, so sánh mã HTTP thực tế với mã HTTP kỳ vọng và lưu kết quả tại:

```text
reports/results/results.json
```

**Tạo báo cáo độ phủ (FR-06)**

```bash
python report.py
```

Báo cáo được lưu tại:

```text
evidence/FR-06/bao_cao_phu.md
```

Báo cáo thể hiện số API đã có ca kiểm thử, số API chưa có ca, độ phủ và kết quả thực thi.

**Đối chiếu Maven (FR-07)**

```bash
python compare_maven.py
```

Báo cáo được lưu tại:

```text
evidence/FR-07/bao_cao_doi_chieu.md
```

Chức năng này cần có dữ liệu kiểm thử Maven phù hợp để thực hiện đối chiếu.

**Chỉnh sửa ca kiểm thử thủ công (FR-08)**

Người dùng có thể chỉnh sửa dữ liệu trong:

```text
reports/generated/testcases.json
```

Các ca kiểm thử được chỉnh sửa thủ công cần được đánh dấu bằng thuộc tính:

```json
"edited_by_human": true
```

Khi chạy lại chức năng sinh ca, chương trình giữ lại các ca đã được đánh dấu chỉnh sửa thủ công.

### 6.3. Kiểm thử công cụ

Kiểm tra bộ sinh ca:

```bash
python tests/test_gen.py
```

Kiểm tra ca kiểm thử với đặc tả OpenAPI:

```bash
python check_gen_openapi.py
```

Kiểm tra cơ chế allowlist:

```bash
python -c "from guard import guard; guard('https://example.org')"
```

Kiểm tra Guard phía Runner:

```bash
python -c "import runner; runner.BASE_URL = 'https://example.org'; runner.main()"
```

Kết quả kỳ vọng là chương trình từ chối địa chỉ không nằm trong allowlist. Các lệnh kiểm tra này không nhằm gửi request đến API bên ngoài.

### 6.4. Dừng các dịch vụ

Dừng Frontend và API trung gian bằng cách nhấn `Ctrl + C` tại các Terminal tương ứng.

Dừng WireMock:

```bash
docker compose -f wiremock/docker-compose.yml down
```

## 7. Kết quả kiểm thử

Kết quả kiểm thử cơ sở trên môi trường WireMock với đặc tả mẫu gồm 3 API:

| API | Phương thức | Ca dương | Thiếu xác thực | Thiếu trường |
|---|---|---:|---:|---:|
| `/api/v1/token/kiem-tra` | POST | 200 | 401 | 400 |
| `/api/v1/danh-muc` | POST | 200 | 401 | 400 |
| `/api/v1/dot-dong-bo/chuan-bi` | POST | 202 | 401 | 400 |

**Tổng hợp kết quả:**

| Chỉ tiêu | Kết quả |
|---|---:|
| Tổng số API mẫu | 3 |
| Tổng số ca kiểm thử | 9 |
| Số ca PASS | 9 |
| Số ca FAIL | 0 |
| Tỷ lệ PASS | 100% |
| Độ phủ API | 100% |
| Kết quả đối chiếu Maven | Theo báo cáo FR-07 |

Các kết quả và minh chứng chi tiết được lưu trong thư mục `reports/` và `evidence/`.

Lưu ý: Kết quả kiểm thử trên là kết quả cơ sở của bộ ca kiểm thử mẫu. Kết quả thực tế có thể thay đổi khi đặc tả OpenAPI, dữ liệu kiểm thử hoặc cấu hình WireMock được thay đổi.

## 8. Phạm vi và hạn chế

- Hệ thống được triển khai và kiểm thử trong môi trường cục bộ.
- Mô hình LLM được chạy nội bộ thông qua Ollama.
- Không gửi đặc tả OpenAPI hoặc dữ liệu ca kiểm thử đến dịch vụ LLM bên ngoài.
- WireMock được sử dụng để giả lập API phục vụ quá trình kiểm thử.
- Hệ thống không gọi trực tiếp API HEMIS thật.
- Không thay đổi luồng xử lý ký số của hệ thống hemis-platform.
- Địa chỉ được phép truy cập được quản lý thông qua `sample_data/allowlist.yaml`.
- Kết quả kiểm thử trên WireMock không thay thế cho kiểm thử trên hệ thống HEMIS thực tế.
- Kết quả sinh ca phụ thuộc vào đặc tả đầu vào và nội dung phản hồi của mô hình LLM.
- Phạm vi đánh giá hiện tại tập trung vào bộ đặc tả API mẫu của đề tài.

## 9. Tài liệu tham khảo

- Tài liệu đặc tả yêu cầu phần mềm SRS-TTTN-P2 phiên bản 0.9.
- Tài liệu hướng dẫn thực hiện đồ án HD-TTTN-P2 phiên bản 1.0.
- OpenAPI Specification: https://spec.openapis.org/oas/v3.0.3
- Ollama: https://ollama.com/
- WireMock: https://wiremock.org/
- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/
- Vite: https://vite.dev/
