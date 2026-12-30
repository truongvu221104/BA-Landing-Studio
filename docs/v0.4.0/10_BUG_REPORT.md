# Nhật ký lỗi

| Hiện tượng | Nguyên nhân | Xử lý và kiểm tra lại |
|---|---|---|
| Nhãn tiếng Việt biến thành dấu hỏi trong bản phát triển | Mã hóa đường ống PowerShell khi sinh tệp | Ghi lại UTF-8, chạy smoke, xem trực tiếp ảnh Order tiếng Việt |
| Nhập ba Order mất nhiều thời gian | Chuyển ảnh gốc sang PNG và tạo ảnh nhỏ đồng loạt | Giữ ảnh gốc theo hash và tạo thumbnail theo yêu cầu. So sánh logs và thời gian nhóm orders |
| Studio không thể lưu ZIP, HTTP 400 | Bài cũ chuyển sang kho tạm nhưng chỉ đưa JSON sang | Sao chép tệp .image của fixture vào cache tạm. Lượt fix chạy orders, studio, browser đều đạt. Không bỏ kiểm tra ảnh thiếu |
| STT có khả năng bị hiểu là checkbox | Dữ liệu A là 1 và B là tiêu đề | Chỉ đọc cặp sau tiêu đề và xác minh bằng kiểm thử workspace |

Các giới hạn còn mở được ghi trong báo cáo cuối. Không dùng log của lượt trung gian làm kết quả nghiệm thu.
