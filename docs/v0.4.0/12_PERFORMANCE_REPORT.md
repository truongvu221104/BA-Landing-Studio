# Hiệu năng thực đo

Đơn vị ms. Bảng dùng trung vị từ times[4] trong performance/stability.json. Cột hồi quy đo khi có tác vụ QA khác chạy đồng thời. Cột đo riêng dùng lại mã cuối khi hồi quy đã kết thúc, chỉ để so sánh hiệu năng.

| Thao tác | Số lần mỗi lượt | Trước | Hồi quy | Đo riêng |
|---|---:|---:|---:|---:|
| Nhập Sinh nhật | 20 | 26.98 | 43.95 | 19.59 |
| Chuyển bước | 200 | 18.31 | 33.89 | 16.55 |
| Sửa thông tin | 30 | 7.62 | 67.61 | 37.55 |
| Mở cấu hình | 30 | 21.94 | 26.95 | 18.43 |
| Chọn cấu hình | 200 | 18.31 | 25.74 | 19.49 |
| Xuất ZIP | 30 | 143.01 | 217.89 | 163.23 |
| Mở ZIP | 30 | 25.16 | 36.25 | 29.98 |
| Tải ảnh | 30 | 31.77 | 51.81 | 37.14 |
| Sinh nội dung | 20 | 53.79 | 91.23 | 55.03 |
| Word nháp | 10 | 698.18 | 1021.97 | 697.24 |

Mốc sửa thông tin cũ chỉ điền một ô. Bản mới mở hộp thoại, điền, lưu và dựng lại phần Order. Hai phép đo có số thao tác khác nhau. Dữ liệu không chứng minh nguyên nhân duy nhất của chênh lệch.

| Thiết bị đo | Trước | Hồi quy | Đo riêng |
|---|---:|---:|---:|
| CPU tích lũy của cây tiến trình, giây | 44.97 | 72.03 | 48.28 |
| RSS tổng lớn nhất quan sát được, MiB | 1273.3 | 1186.7 | 1286.6 |
| Thời gian thử, giây | 27.462211900012335 | 45.35412350000115 | 29.076506200013682 |

RSS cộng trên nhiều tiến trình có thể tính trùng vùng dùng chung. Bài ngắn không loại trừ rò rỉ khi chạy lâu.

## Order thật

Thời gian mở đến khi có nav đo trong journeys, bao gồm đọc tệp và phản hồi HTTP. Đơn vị giây, trung vị năm kích thước màn hình. Có thêm xử lý ảnh nhúng trên bản mới.

| File | Trước | Sau |
|---|---:|---:|
| T031 | 1.412 | 1.395 |
| T028 | 0.367 | 0.368 |
| T037 | 0.875 | 0.870 |

## Thử bổ sung

audit_ui.py đo trong Edge. Thời gian chuyển sheet và chức năng gồm cập nhật DOM và tính bố cục. Tìm kiếm không gồm 350 ms debounce. Dữ liệu 5.001 hàng có một hàng tên và 5.000 hàng QA. Không có chức năng tương đương để đo trước.

- Đổi sheet T031 mất 8.60 ms (15 lần).
- Đổi chức năng T031 mất 12.50 ms (18 lần).
- Nhập bảng 5.001 hàng mất 1507.12 ms (1 lần).
- Dựng trang lưới lớn mất 14.25 ms (12 lần).
- Tìm toàn workbook lớn mất 39.45 ms (10 lần).

## Khởi động và tài liệu lớn

| Thao tác | Trước | Hồi quy | Đo riêng |
|---|---:|---:|---:|
| Khởi động qua Python, giây | 1.916 | 2.381 | 2.011 |
| Khởi động qua BAT lần đầu trong test, giây | 3.657 | 4.953 | 4.046 |
| Word 30 chức năng, 10 giao diện, ms | 2555.71 | 3132.58 | 2976.81 |
| Word 50 chức năng, 30 giao diện, ms | 4530.39 | 6079.55 | 5051.95 |
| Word 100 chức năng, 50 giao diện, ms | 9813.64 | 14272.77 | 10651.52 |
