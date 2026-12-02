# CÔNG CỤ SINH CA KIỂM THỬ API TỪ ĐẶC TẢ OPENAPI BẰNG MÔ HÌNH NGÔN NGỮ LỚN

## 1. Giới thiệu đề tài

Đề tài xây dựng công cụ đọc đặc tả OpenAPI 3, sử dụng mô hình ngôn ngữ lớn chạy nội bộ để hỗ trợ sinh ca kiểm thử API, thực thi các ca kiểm thử trên WireMock và xuất báo cáo kết quả.

Công cụ hỗ trợ sinh ca kiểm thử dương, ca thiếu xác thực và ca thiếu trường bắt buộc. Hệ thống sử dụng cơ chế allowlist để giới hạn địa chỉ được phép truy cập, đảm bảo quá trình kiểm thử diễn ra trong môi trường lab.

- Nhóm thực hiện: Nhóm 02.
- Mã đề tài: P2.
- Tài liệu đặc tả: SRS-TTTN-P2 phiên bản 0.9.
- Tài liệu hướng dẫn: HD-TTTN-P2 phiên bản 1.0.

## 2. Thành viên và phân công

| Thành viên | Chức năng phụ trách |
|---|---|
| Trương Nhựt Minh | FR-01, FR-02, FR-03, FR-04, FR-08 |
| Nguyễn Ngọc Lương | FR-05, FR-06, FR-07 |

## 3. Công nghệ sử dụng

| Công nghệ | Phiên bản thực tế |
|---|---|
| Windows | Windows 11 |
| Python | 3.14.10 |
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
| main.py | Đọc và kiểm tra đặc tả OpenAPI |
| gen.py | Sinh ca kiểm thử |
| guard.py | Kiểm tra địa chỉ theo allowlist |
| runner.py | Thực thi ca kiểm thử |
| report.py | Tạo báo cáo độ phủ |
| compare_maven.py | Đối chiếu độ phủ với bộ kiểm thử Maven |
| check_gen_openapi.py | Kiểm tra ca sinh ra với OpenAPI |
| sample_data/ | Đặc tả OpenAPI và cấu hình mẫu |
| templates/ | Khuôn dữ liệu ca kiểm thử |
| tests/ | Mã kiểm thử và dữ liệu kiểm thử |
| wiremock/ | Cấu hình Docker và mapping WireMock |
| reports/generated/ | Ca kiểm thử được sinh |
| reports/results/ | Kết quả thực thi |
| docs/ | Tài liệu dự án |
| evidence/ | Minh chứng kiểm thử |

## 5. Hướng dẫn cài đặt

### 5.1. Clone repository

    git clone https://github.com/TruongMih/N02_P2_Sinh_kiem_thu_API.git
    cd N02_P2_Sinh_kiem_thu_API

### 5.2. Tạo môi trường ảo Python

    python -m venv .venv

Kích hoạt môi trường ảo trên Windows bằng Git Bash:

    source .venv/Scripts/activate

### 5.3. Cài đặt thư viện

    python -m pip install prance==26.7.19.0 openapi-spec-validator==0.9.0 PyYAML==6.0.4 jsonschema==4.26.0 requests==2.34.2

### 5.4. Chuẩn bị mô hình LLM

Cài đặt Ollama và tải mô hình:

    ollama pull qwen2.5-coder:1.5b

Kiểm tra mô hình:

    ollama list

Đảm bảo dịch vụ Ollama đang hoạt động trên máy cục bộ trước khi sinh ca kiểm thử.

### 5.5. Khởi động WireMock

Mở Docker Desktop và chạy:

    docker compose -f wiremock/docker-compose.yml up -d

Kiểm tra container:

    docker ps

Kiểm tra các mapping:

    curl http://localhost:8089/__admin/mappings

WireMock hoạt động tại http://localhost:8089 và được giới hạn truy cập trên máy cục bộ.

## 6. Hướng dẫn sử dụng

### 6.1. Đọc đặc tả OpenAPI (FR-01)

    python main.py

Công cụ đọc đặc tả mẫu và liệt kê phương thức, đường dẫn API.

### 6.2. Sinh ca kiểm thử (FR-02, FR-03)

    python gen.py --spec sample_data/openapi.yaml --out-dir reports/generated

Kết quả được lưu tại:

    reports/generated/testcases.json

Bộ ca kiểm thử gồm ca dương, ca thiếu xác thực và ca thiếu trường bắt buộc.

### 6.3. Thực thi ca kiểm thử (FR-05)

    python runner.py

Công cụ gửi request đến WireMock và so sánh mã HTTP thực tế với mã HTTP kỳ vọng.

Kết quả được lưu tại:

    reports/results/results.json

### 6.4. Xuất báo cáo độ phủ (FR-06)

    python report.py

Báo cáo được lưu tại:

    evidence/FR-06/bao_cao_phu.md

Báo cáo thể hiện số API đã có ca kiểm thử, số API chưa có ca, độ phủ và kết quả thực thi.

### 6.5. Đối chiếu Maven (FR-07)

    python compare_maven.py

Báo cáo được lưu tại:

    evidence/FR-07/bao_cao_doi_chieu.md

Cần có mã nguồn kiểm thử Maven của hemis-platform để thực hiện đối chiếu. Đường dẫn hiện được cấu hình trong compare_maven.py.

Nếu không có mã nguồn Maven, chương trình ghi nhận kết quả N/A.

### 6.6. Chỉnh sửa ca kiểm thử thủ công (FR-08)

Người dùng có thể chỉnh sửa mã HTTP kỳ vọng trong testcases.json và đặt thuộc tính edited_by_human thành true.

Khi chạy lại lệnh sinh ca, công cụ giữ lại các ca đã được đánh dấu chỉnh sửa thủ công.

### 6.7. Dừng WireMock

    docker compose -f wiremock/docker-compose.yml down

## 7. Kiểm thử công cụ

### 7.1. Kiểm tra bộ sinh ca

    python tests/test_gen.py
    python check_gen_openapi.py

### 7.2. Kiểm tra cơ chế allowlist (FR-04)

    python -c "from guard import guard; guard('https://example.org')"

Kiểm tra Guard phía Runner:

    python -c "import runner; runner.BASE_URL = 'https://example.org'; runner.main()"

Kết quả kỳ vọng: chương trình từ chối địa chỉ ngoài allowlist và dừng với mã thoát khác 0.

Các lệnh trên kiểm tra cơ chế từ chối địa chỉ, không gửi request đến API bên ngoài.

## 8. Kết quả kiểm thử

Kết quả kiểm thử tích hợp ngày 02/12/2026:

| API | Phương thức | Ca dương | Thiếu xác thực | Thiếu trường |
|---|---|---|---|---|
| /api/v1/token/kiem-tra | POST | 200 | 401 | 400 |
| /api/v1/danh-muc | POST | 200 | 401 | 400 |
| /api/v1/dot-dong-bo/chuan-bi | POST | 202 | 401 | 400 |

| Chỉ tiêu | Kết quả |
|---|---|
| Tổng số API mẫu | 3 |
| Tổng số ca kiểm thử | 9 |
| Số ca PASS | 9 |
| Số ca FAIL | 0 |
| Tỷ lệ thành công | 100% |
| Độ phủ API | 100% |
| Thời gian sinh 9 ca trên 3 API | 18,087 giây |
| Đối chiếu Maven | N/A |

Các minh chứng được lưu trong thư mục evidence/.

Kết quả trên phản ánh bộ ca kiểm thử hiện tại, không đại diện cho toàn bộ tình huống kiểm thử có thể xảy ra.

## 9. Phạm vi và hạn chế

- Chỉ thực hiện kiểm thử trong môi trường lab.
- Sử dụng mô hình ngôn ngữ lớn chạy nội bộ thông qua Ollama.
- Không gửi đặc tả OpenAPI hoặc ca kiểm thử đến dịch vụ LLM bên ngoài.
- Không gọi API HEMIS thật.
- Không sửa luồng ký số của hemis-platform.
- Địa chỉ được phép truy cập được quản lý bằng sample_data/allowlist.yaml.
- FR-07 chưa đủ dữ liệu Maven để nghiệm thu.
- API danh mục trong đặc tả mẫu hiện sử dụng POST thay cho GET; thay đổi này cần được giảng viên xác nhận.
- Thời gian sinh ca được đo trên đặc tả gồm 3 đường dẫn, chưa đánh giá trên đặc tả gồm 15 đường dẫn.
- Kết quả kiểm thử trên WireMock không thay thế kiểm thử hệ thống HEMIS thực tế.