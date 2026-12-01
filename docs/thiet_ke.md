# THIẾT KẾ KHUÔN TỆP CA KIỂM THỬ API

## 1. Thông tin chung

- Đề tài: Công cụ sinh ca kiểm thử API từ đặc tả OpenAPI bằng mô hình ngôn ngữ lớn.
- Tài liệu căn cứ: SRS-TTTN-P2 phiên bản 0.9.
- Tài liệu hướng dẫn: HD-TTTN-P2 phiên bản 1.0.
- Phạm vi: Thiết kế khuôn dữ liệu ca kiểm thử phục vụ giao diện IF-02 và thực thể DR-02.
- Định dạng được lựa chọn: JSON.

## 2. Yêu cầu dữ liệu

Theo DR-02,các thuộc tính tối thiểu sau:

| STT | Thuộc tính | Ý nghĩa |
|---|---|---|
| 1 | Mã ca | Định danh ca kiểm thử |
| 2 | Phương thức | Phương thức HTTP |
| 3 | Đường dẫn | Đường dẫn API |
| 4 | Đầu vào | Dữ liệu đầu vào của ca |
| 5 | Mã kỳ vọng | Mã HTTP kỳ vọng |
| 6 | Cờ đã sửa tay | Cho biết ca đã được chỉnh sửa thủ công hay chưa |

Ràng buộc: Mã ca không được trùng trong cùng một lần sinh.

### 3. Cấu trúc JSON được lựa chọn


Mỗi ca gồm các trường:

| Trường | Kiểu dữ liệu | Ý nghĩa |
|---|---|---|
| `id` | string | Mã ca kiểm thử duy nhất |
| `method` | string | Phương thức HTTP |
| `path` | string | Đường dẫn API trong OpenAPI |
| `input` | object | Thông tin đầu vào |
| `expectedStatus` | integer | Mã HTTP kỳ vọng |
| `edited_by_human` | boolean | Đánh dấu ca đã được sửa thủ công |

Trường `input` gồm bốn thành phần:

| Trường | Kiểu dữ liệu | Ý nghĩa |
|---|---|---|
| `headers` | object | HTTP headers |
| `pathParams` | object | Tham số đường dẫn |
| `queryParams` | object | Tham số query |
| `body` | object, array hoặc null | Nội dung request body |

Các tên khóa và cấu trúc chi tiết là quyết định thiết kế của nhóm, không phải tên khóa bắt buộc được quy định nguyên văn trong SRS.

### 3.1. Khuôn dữ liệu JSON

```json
{
  "testCases": [
    {
      "id": "TC_001",
      "method": "POST",
      "path": "/example",
      "input": {
        "headers": {},
        "pathParams": {},
        "queryParams": {},
        "body": null
      },
      "expectedStatus": 200,
      "edited_by_human": false
    }
  ]
}
```

Đây chỉ là ví dụ về cấu trúc dữ liệu, không phải ca kiểm thử HEMIS thực tế.

### 3.2. Quy tắc xử lý

1. Mã ca kiểm thử không được trùng trong cùng một lần sinh.
2. Phương thức và đường dẫn phải tồn tại trong đặc tả OpenAPI.
3. Dữ liệu đầu vào phải phù hợp với đặc tả.
4. HTTP kỳ vọng phải được xác định theo đặc tả và quy tắc kiểm thử.
5. Trường `edited_by_human` mặc định là `false` đối với ca mới chưa được chỉnh sửa.
6. Khi triển khai FR-08, ca có `edited_by_human=true` phải được bảo toàn khi sinh lại.

## 4. Nguyên tắc sinh dữ liệu

- Chỉ sử dụng phương thức và đường dẫn có trong đặc tả OpenAPI.
- Không tự tạo trường request ngoài đặc tả.
- Mã HTTP kỳ vọng được xác định từ đặc tả và quy tắc kiểm thử, không tin trực tiếp giá trị do LLM đề xuất.
- Ca đã được người dùng sửa tay phải được bảo toàn khi thực hiện sinh lại theo FR-08.
- Không gửi đặc tả hoặc dữ liệu kiểm thử nội bộ tới dịch vụ LLM bên ngoài lab.
