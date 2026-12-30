# Mốc 0.3.2-rc1

Chạy Python 3.12 từ .venv với BA_QA_OUTPUT trỏ vào artifacts/v0.4.0/baseline. Runner xóa OPENAI_API_KEY khỏi môi trường con, dùng thư mục tạm và Edge. Kết quả 24/24 nhóm đạt, không có nhóm bị chặn. Có cảnh báo openpyxl về tên sheet dài hơn 31 ký tự. Lệnh python mặc định trỏ Microsoft Store nên dùng đường dẫn .venv trực tiếp.

Xem baseline/test-results/suite.json, baseline/logs/journeys.log, baseline/performance/stability.json và screenshots/before. Các thời gian import, chuyển bước và Word đối chiếu trong 12_PERFORMANCE_REPORT.md. Ảnh real-comparison.png được chụp bổ sung từ bản sao lưu trước sửa.
