# Chọn phương thức

- ChatGPT thủ công mặc định. Nhấn Hỏi ChatGPT trên bước hiện tại, hoặc Phân tích thêm với AI tại Order. Không cần khóa API. Không tự tải ảnh lên.
- Browser hiển thị không được hỗ trợ. Mở URL dùng tab mới của trình duyệt đang chạy ứng dụng.
- API chỉ cho chức năng Order, Vision, metadata và phân tích tài liệu thư viện cũ. Cần chủ động chọn API, bật cho phép tính phí, lưu, thiết lập OPENAI_API_KEY trong môi trường server và xác nhận tác vụ. BA_MODEL và BA_VISION_MODEL độc lập với yêu cầu ChatGPT. Kiểm tra cấu hình chi phí trước khi bật. Đặt số lần thử bằng 0 để tránh gọi lại. Timeout áp dụng cho từng lần gọi. Không suy ra quyền truy cập ChatGPT Project từ khóa API.

Muốn quay về thủ công, chọn Ngắt kết nối hoặc Khôi phục mặc định. Ngắt kết nối xóa URL và tắt API, không đăng xuất ChatGPT. Phân tích Excel theo luật luôn độc lập.
