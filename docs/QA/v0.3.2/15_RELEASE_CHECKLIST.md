# Ứng viên nội bộ 0.3.2-rc1

SHA-256 của gói 89343a3864b1aa4bb79c1a636f9fecf5d7b29c3a369ae1de2bf09114d479c4d5

Đã giải nén vào thư mục sạch, tạo venv cách ly, cài dependency từ khai báo và chạy pip check. Gói chỉ có mẫu demo, không kèm nguồn nội bộ, cache, khóa, backup hay bảng bằng chứng. Không có thay đổi DB. Xem tests/package.py, logs/clean-final.log và test-results/clean.json.

|Nhóm trên bản sạch|Kết quả|Giây|
|---|---|---|
|stability|PASS|29.602|
|business|PASS|2.721|
|decisions|PASS|2.074|
|startup|PASS|10.394|
|images|PASS|11.961|
|integrity|PASS|4.708|
|recovery|PASS|6.04|
|zoom|PASS|8.56|

Chạy start.bat trong thư mục mới. Xem README.md về cài đặt, cổng, dữ liệu và kiểm thử lại. Chưa thông qua phát hành chính thức do thiếu AI thật, Vision thật, soát Word đầy đủ và xác nhận VH. Không đưa artifact nội bộ ra ngoài.

Các đường dẫn bằng chứng tính từ [artifacts/v0.3.2](../../../artifacts/v0.3.2/).
