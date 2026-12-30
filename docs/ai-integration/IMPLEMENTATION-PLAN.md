# Tiến độ và điều kiện nghiệm thu

| Phase | Kết quả | Phạm vi |
|---|---|---|
|00|PASS|Khảo sát, chạy baseline trên bản sao|
|01|PASS|Điều phối thủ công và API cũ, không chuyển dự phòng|
|02|NOT SUPPORTED|Chỉ mở liên kết, không có kênh được xác minh để gửi và đọc tự động|
|03|PASS|Cấu hình, kiểm tra URL, yêu cầu thử, ngắt và đặt lại|
|04|PASS|Không gửi tự động, mặc định cần BA tự đối chiếu trước khi sao chép. Xác minh từ nền tảng BLOCKED|
|05|PASS|Bảy template và một mẫu thử|
|06|PASS|Kiểm tra cấu trúc, tham chiếu, đối chiếu nguồn và lưu đề xuất riêng. Ngữ nghĩa cần BA duyệt|
|07|PASS|Một yêu cầu thủ công tại một thời điểm, lịch sử, tiếp tục, hủy hoặc thử lại. Không xếp nhiều yêu cầu chờ gửi|
|08|PASS|Origin, xác nhận API, hạn chế dữ liệu, thông báo tiếng Việt. Không quan sát được phiên Edge|
|09|BLOCKED|Có kiểm thử cục bộ. Chưa nghiệm thu hội thoại thật|

Chỉ mở rộng Browser Provider khi có phương thức được phép, có khả năng xác minh đích, phiên, model và mode ngay lúc gửi, định danh phản hồi và phạm vi truy cập tối thiểu.
