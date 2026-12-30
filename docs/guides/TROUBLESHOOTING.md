# Xử lý lỗi
- Trang trống sau đổi máy hoặc cổng. Kiểm tra đúng hồ sơ và cổng, BA_HOME, sau đó phục hồi JSON hoặc ZIP.
- Offline. Xem sync.log, kiểm tra quyền đọc nguồn và ghi contributions. Chọn Đồng bộ. Vẫn dùng cache và nhập thủ công.
- Sai hash. Dừng phát hành, kiểm tra bản sao nguồn, không sửa manifest bằng tay. Nếu cache bị hỏng vật lý, dừng app, giữ bản sao thư mục và chuyển sang workspace phục hồi đã kiểm.
- Khóa tồn tại sau mất điện. Người quản lý kiểm tra không còn tiến trình phát hành trên bất kỳ máy nào, sao lưu nguồn, xác minh manifest và đổi tên thư mục khóa mồ côi trước khi thử lại.
- Chờ quá lâu. Yêu cầu trình duyệt có thể hết hạn trong khi hệ điều hành đang xử lý. Kiểm tra phiên bản và inbox trước khi lặp lại.
- API lỗi. Lưu nháp, giảm số đoạn, kiểm tra khóa hoặc hạn mức. Không dán khóa vào tài liệu, log hay cấu hình chia sẻ.
- Import lỗi. Xuất lại DOCX chuẩn, chấp nhận sửa đổi trên Lark trước khi tải. Kiểm tra nội dung nhúng và kích thước. Không đổi đuôi DOCM để nhập.