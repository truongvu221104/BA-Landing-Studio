# Giới hạn đã biết

- Phương thức thủ công không thể kiểm tra đăng nhập, quyền truy cập Project, model hay chế độ trên máy chủ. Không có kết nối tự động hoặc xác minh model giả. Trình duyệt có thể chặn tab hoặc clipboard.
- Prompt và JSON gốc chỉ xem được trong tab hiện tại. Sau reload, có thể dựng lại prompt của yêu cầu đang mở nếu nguồn còn khớp. Dán lại phản hồi chưa áp dụng. Bản ghi cũ chỉ có metadata, không thể phục dựng nội dung đã đóng.
- Kho đề xuất chứa các mục đã được chọn áp dụng. Chỉ quyết định áp dụng hoặc từ chối trong màn hình rà soát. Không tự động viết lại biểu mẫu chính. Không hỗ trợ áp dụng lại ghi chú của phiên bản khác. Một cấp hoàn tác theo cơ chế hiện tại.
- Không tự phân nhóm câu chữ thành chức năng hoặc mâu thuẫn nếu schema không có nhãn tương ứng. Phạm vi lấy từ template hiện có của từng bước.
- Một yêu cầu hoạt động cho mỗi origin. Hết hạn theo thời gian chờ hiện có sau khi xác nhận gửi hoặc chuyển sang nhập kết quả. Tối đa 80 yêu cầu đã đóng. Dữ liệu cục bộ cần được bảo vệ trên thiết bị tin cậy.
- Không thử tài khoản ChatGPT, API tính phí hay Drive thật. Chưa kiểm định toàn diện WCAG bằng công nghệ hỗ trợ. Xem danh sách kiểm thử trong TEST-REPORT.md.
