# Giao thức 1
1. Mở ứng dụng đọc cache và cấu hình. Nếu bật tự đồng bộ, POST /shared với op sync. Có thể đồng bộ thủ công.
2. Đọc ID, schema 1, compatibility 0.4.x và số phiên bản. Từ chối đi lùi hoặc hai manifest khác nhau cùng ID và phiên bản. Đổi ID cần kết nối lại.
3. Giữ snapshot cũ. Kiểm tra hash đối tượng cục bộ. Chỉ đọc đối tượng thiếu hoặc hỏng từ nguồn. Kiểm kích thước và SHA-256, ghi tệp tạm cùng thư mục, flush, fsync, đổi tên. Kiểm các bản ghi rồi mới thay manifest. Nếu lỗi, các tệp chưa tham chiếu không có hiệu lực. Cache hợp lệ không đọc lại toàn bộ byte từ nguồn mỗi lần.
4. Ghi last-sync.json và sync.log. Lỗi I/O khi sync thử lại một lần. Trình duyệt giới hạn chờ 30 giây, hệ điều hành có thể vẫn đang chờ I/O. Khi mất mạng dùng cache, không tự gửi hàng đợi.
5. Gửi từng UUID, không thay nội dung cũ. Duyệt gắn hash cụ thể. Phát hành dưới khóa tạo thư mục độc quyền, đối chiếu base, ID, hash, nguồn và version. Ghi object, xác minh, lưu snapshot rồi đổi manifest. Rollback tạo phiên bản cao hơn trỏ tới danh sách cũ. Chỉ rollback snapshot đã thấy tại máy và còn đủ object ở nguồn.

Hash kiểm tra toàn vẹn, không chứng thực bên phát hành. Chống thay thế độc hại phụ thuộc quyền ghi thư mục. Thử nghiệm gián đoạn dùng lỗi ghi trước commit, chưa thử cắt điện.