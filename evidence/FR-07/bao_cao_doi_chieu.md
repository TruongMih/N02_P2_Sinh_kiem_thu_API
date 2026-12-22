# BÁO CÁO ĐỐI CHIẾU MAVEN - FR-07

- Thời gian tạo: 17/12/2026 11:06:50
- Tổng đường dẫn API trong OpenAPI: 3
- Tổng test case do công cụ sinh: 9
- Số file Java có khai báo baseline: 1
- Số API trong Maven baseline inventory: 3
- Số đường dẫn đối chiếu được với Maven baseline: 3
- Tỷ lệ đối chiếu Maven baseline: 100.00%
- Số đường dẫn được test sinh bao phủ: 3
- Tỷ lệ bao phủ đường dẫn của test sinh: 100.00%

## 1. Bảng đối chiếu

| Method | Đường dẫn API | Test sinh | Maven baseline inventory |
|---|---|---|---|
| POST | `/api/v1/danh-muc` | Có | Có khai báo |
| POST | `/api/v1/dot-dong-bo/chuan-bi` | Có | Có khai báo |
| POST | `/api/v1/token/kiem-tra` | Có | Có khai báo |

## 2. Thống kê test case theo API

| Method | Đường dẫn | Số test case | Expected status |
|---|---|---:|---|
| POST | `/api/v1/danh-muc` | 3 | 200, 400, 401 |
| POST | `/api/v1/dot-dong-bo/chuan-bi` | 3 | 202, 400, 401 |
| POST | `/api/v1/token/kiem-tra` | 3 | 200, 400, 401 |

## 3. Nguồn Maven baseline

- `src/test/java/baseline/ApiCoverageTest.java`

## 4. Phương pháp và giới hạn

- Đọc danh sách API từ OpenAPI.
- Đọc method, path và expectedStatus từ testcases.json.
- Quét khai báo ApiEndpoint trong mã Java thuộc Maven baseline.
- So sánh method và path giữa các nguồn dữ liệu.
- Maven baseline do nhóm tự xây dựng, không phải bộ test Maven gốc của HEMIS.
- ApiCoverageTest hiện kiểm tra cấu trúc danh sách API, không gọi API thật.
- Vì vậy, Maven baseline inventory chỉ phản ánh API được khai báo, không chứng minh API đã được kiểm thử thực tế.
- Tỷ lệ bao phủ đường dẫn không đồng nghĩa với tỷ lệ test PASS.

## 5. Kết luận

Công cụ sinh tạo 9 test case cho 3 đường dẫn API.
Có 3/3 đường dẫn được test sinh bao phủ (100.00%).
Maven baseline có 3 khai báo method/path, đối chiếu được 3/3 đường dẫn.
Kết quả này là đối chiếu trên bộ dữ liệu hiện có, không phải kết quả kiểm thử API HEMIS thực tế.
