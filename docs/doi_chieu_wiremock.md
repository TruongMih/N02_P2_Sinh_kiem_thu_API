# BÁO CÁO ĐỐI CHIẾU OPENAPI VÀ WIREMOCK

## 1. Mục đích

Kiểm tra sự tương thích giữa đặc tả OpenAPI và các cấu hình giả lập API (mapping) trong WireMock, phục vụ công tác kiểm thử tích hợp hệ thống.

## 2. Môi trường kiểm thử

- Công cụ: Docker Desktop, WireMock 3.9.1.
- Địa chỉ WireMock: `http://localhost:8089`.
- Đặc tả API: `sample_data/openapi.yaml`.
- Bộ cấu hình: `wiremock/mappings/`.
- Ngày kiểm thử: 02/12/2026.

## 3. Danh sách API cần đối chiếu

| STT | API | Phương thức | HTTP theo OpenAPI |
|---|---|---|---|
| 1 | `/api/v1/token/kiem-tra` | POST | 200, 400, 401 |
| 2 | `/api/v1/danh-muc` | POST | 200, 400, 401, 404 |
| 3 | `/api/v1/dot-dong-bo/chuan-bi` | POST | 202, 400, 401 |

## 4. Kết quả kiểm tra thực tế

### 4.1. API tải danh mục

| Ca kiểm thử | HTTP kỳ vọng | HTTP thực tế | Kết quả |
|---|---|---|---|
| TC_004 | 200 | 200 | PASS |
| TC_005 | 401 | 401 | PASS |
| TC_006 | 400 | 400 | PASS |

### 4.2. Đối chiếu các mapping

WireMock đã khởi động thành công và nạp đầy đủ 8 mapping. Mapping số 07 được điều chỉnh để tương thích với WireMock 3.9.1.

### 4.3. API kiểm tra token

| Ca kiểm thử | HTTP kỳ vọng | HTTP thực tế | Kết quả |
|---|---|---|---|
| TC_001 | 200 | 200 | PASS |
| TC_002 | 401 | 401 | PASS |
| TC_003 | 400 | 400 | PASS |

### 4.4. API chuẩn bị đợt đồng bộ

| Ca kiểm thử | HTTP kỳ vọng | HTTP thực tế | Kết quả |
|---|---|---|---|
| TC_007 | 202 | 202 | PASS |
| TC_008 | 401 | 401 | PASS |
| TC_009 | 400 | 400 | PASS |

## 5. Nhận xét

- Tổng số API: 3.
- Tổng số mapping: 8.
- Tổng số ca kiểm thử: 9.
- Số ca PASS: 9.
- Số ca FAIL: 0.
- Tỷ lệ kiểm thử thành công: 100%.
- Độ phủ API: 100%.

Kết quả thực thi được lưu tại `evidence/FR-05/results.json`.

Báo cáo độ phủ được lưu tại `evidence/FR-06/bao_cao_phu.md`.

Trường hợp HTTP 404 của API tải danh mục chưa được thực thi trong bộ 9 ca kiểm thử hiện tại.

## 6. Kết luận

Môi trường WireMock đã hoạt động thành công. Cả 9 ca kiểm thử đều nhận được mã HTTP phù hợp với kỳ vọng trên đặc tả OpenAPI hiện tại. Quá trình kiểm thử được thực hiện trong môi trường giả lập cục bộ, không gọi API HEMIS thật.