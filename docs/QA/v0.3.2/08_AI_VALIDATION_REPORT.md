# Phân tích Order và Vision

Hai ca thật I04 và I05 BLOCKED vì chưa có đủ quyền gửi dữ liệu và ngân sách API. Không gửi Order hay ảnh nội bộ ra ngoài. Không có số liệu thực về độ chính xác OCR, chi phí hay độ trễ mạng.

Bộ giả lập kiểm tra thiếu khóa, lỗi HTTP, timeout, JSON, yêu cầu lặp, cache, vùng cắt, token và giữ quyết định khi nhận đề xuất. Đã giới hạn thử lại một lần cho 429 và một số lỗi 5xx. Cache Order trong bộ nhớ tiến trình, Vision trong .studio. Số token từ mock chỉ kiểm phép tính.

Đối chiếu logs/before-ai.log, final/logs/mock_ai.log và final/logs/ai_pipeline.log. Khi được duyệt, dùng bộ dữ liệu đã cho phép, so từng yêu cầu và vùng ảnh với nhãn BA, ghi sai lệch, token, chi phí và xác minh quyết định đã khóa trước khi nghiệm thu.

Các đường dẫn bằng chứng tính từ [artifacts/v0.3.2](../../../artifacts/v0.3.2/).
