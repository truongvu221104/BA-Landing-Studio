# Kiểm tra tích hợp AI
Mock HTTP trong test.py, check_flow.py, test_studio.py và tests/integration/mock_ai.py. Playwright chặn /vision trong recovery.py. Môi trường con bỏ OPENAI_API_KEY. Không gửi dữ liệu thật.

- Đối chiếu khóa dòng S1!1. Thử JSON sai, thiếu, trống, trùng, nguồn lạ, key sai, timeout, ngắt kết nối và HTTP 400, 401, 429, 500. Xác nhận dự án không đổi khi lỗi và giữ tính năng đã duyệt.
- Crop 400×400 với khung 100–300 trên thang 1000 và biên 15 px trả ảnh 110×110. Kiểm tra câu hỏi và ô sai kiểu. Đơn giá giả lập 1 và 2 USD mỗi triệu token, 100 vào và 20 ra cho 0,00014 USD. Kiểm tra cache khi đổi prompt, model, ghi chú, context và danh sách ảnh.
- Edge kiểm tra lựa chọn Khác, VH, hai nút trùng tên, khóa, thay ảnh, V1/V2 và gọi lại. Hành trình không bấm AI không phát sinh /ai hoặc /vision.

Live API và Vision đều BLOCKED do thiếu phê duyệt gửi dữ liệu và chi phí. Chưa thể đánh giá OCR, suy diễn phần thưởng, diff ngữ nghĩa, chi phí thật hoặc độ đúng vị trí trên ảnh thật. Đề xuất AI cần BA rà soát.
