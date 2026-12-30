# Giới hạn

- Không có kết nối tự động đã xác minh. Không biết quyền truy cập, trạng thái đăng nhập, Project, model hiển thị, mode, hạn mức, lúc trả lời xong hay model máy chủ. Trường model là yêu cầu của BA. Strict Mode yêu cầu BA tự đánh dấu trước khi sao chép và xác nhận gửi. Tắt Strict vẫn không tự gửi.
- Hàng đợi thủ công chỉ giữ một yêu cầu cho toàn origin. Không đồng bộ giữa hồ sơ Edge hay cổng khác. Timeout kiểm tra khi thao tác. Nội dung JSON chưa duyệt chỉ nằm trong hộp thoại. Lịch sử không bao gồm các lệnh API cũ.
- Đề xuất thuộc đúng phiên bản, không tự đưa vào Word, ZIP hoặc dữ liệu đã chốt. Ghi nhận câu trả lời trong đề xuất là ghi chú cục bộ. Chỉ đối chiếu tự động được một số mâu thuẫn rõ ràng như trường rules khác nguồn đã chốt. Cần BA rà soát ý nghĩa và căn cứ thực tế.
- API cũ giữ schema, xác nhận và luồng xử lý riêng. Không có API mới cho các bước còn lại. Chưa kiểm thử tài khoản thật hoặc đồng bộ Google Drive thật.
- Nếu còn tiến trình backend chạy từ trước, cần khởi động lại để nhận kiểm soát phía máy chủ. Cổng khác có localStorage riêng.
