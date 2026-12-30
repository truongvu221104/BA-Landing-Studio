# Bảo toàn dự án

Đã tái hiện trường fields sai kiểu làm thay dự án hiện hành. Bổ sung kiểm schema và dòng UI trước khi nhận dữ liệu. F01 kiểm mất mạng, JSON lỗi và phục hồi. F02 kiểm hai tab, quota, nút trùng tên và ảnh thiếu. Đối chiếu logs/before-integrity.log, final/logs/integrity.log và final/logs/recovery.log.

Clipboard Windows trong Edge có cửa sổ đạt 3/3 chuỗi thử với tiếng Việt, xuống dòng và tab. Xem logs/clipboard.log. Thử headless không đủ bằng chứng cho clipboard hệ điều hành. Lệnh run_qa.bat clipboard thay đổi nội dung clipboard.

Nếu gặp lỗi lưu, giữ tab đang có dữ liệu, tránh ghi song song và tải ZIP kèm ảnh khi kết nối phục hồi. Mở lại trong phiên riêng và kiểm ảnh, quyết định VH, số lượng chức năng. Khôi phục từ bản ZIP tốt gần nhất nếu file hỏng. Kiểm thử không chứng minh phục hồi được mọi sửa đổi chưa lưu.

Các đường dẫn bằng chứng tính từ [artifacts/v0.3.2](../../../artifacts/v0.3.2/).
