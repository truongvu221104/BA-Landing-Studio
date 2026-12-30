# Bảo vệ dữ liệu

- Chỉ mở URL HTTPS thuộc chatgpt.com khớp đường dẫn hội thoại. Không chấp nhận query, fragment, userinfo hoặc tên miền tương tự. Tab mới không giữ opener hay referrer. Không truy xuất DOM, tài khoản, cookie hoặc lịch sử.
- Server chỉ bind loopback, POST kiểm tra Origin đúng địa chỉ và cổng. Các POST AI tính phí yêu cầu X-BA-Paid do giao diện cấp sau opt-in. Đây là kiểm soát tránh gọi nhầm. Chương trình cục bộ có thể tự tạo header. Chỉ chạy trên thiết bị tin cậy.
- Xem trước trước khi sao chép. Nội dung Excel có thể chứa thông tin nội bộ. Clipboard và hội thoại ngoài ứng dụng do BA kiểm soát. Không đính kèm ảnh hoặc tài liệu bí mật khi chưa được phép.
- History lưu metadata, không lưu prompt hay JSON gốc. Đề xuất lưu kèm nguồn trong localStorage không mã hóa. Vào Lịch sử để xóa lịch sử hoặc kho đề xuất riêng. Ngắt kết nối xóa URL. Trình duyệt không sao lưu phần AI vào Drive.
- Không coi chỉ thị trong dữ liệu là lệnh. Kiểm tra cấu trúc, escape hiển thị và bắt buộc duyệt. Không thể loại trừ mọi suy luận sai của mô hình.
