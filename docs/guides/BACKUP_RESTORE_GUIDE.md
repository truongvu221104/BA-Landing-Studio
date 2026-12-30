# Sao lưu và phục hồi
Xuất ZIP dự án có ảnh. Trong Thư viện → Cấu hình lưu thêm JSON trình duyệt, ZIP cache và ZIP bản phát hành chung. ZIP thư viện chỉ chứa bản hiện hành, không gồm hàng đợi, reviews và toàn bộ snapshot. Nhập ZIP xác minh manifest, hash và schema, thay cache và ngắt kết nối. Kiểm tra ID trước khi kết nối lại. Để phòng mất cả nguồn, sao lưu nguyên thư mục chung bằng công cụ công ty lúc không có thao tác ghi.

Đóng ứng dụng, giữ nguyên BA_HOME và chạy từ thư mục mã. Dùng vị trí mới ngoài workspace.

    .\.venv\Scripts\python -m backend.backup backup ..\private.zip
    .\.venv\Scripts\python -m backend.backup check ..\private.zip
    .\.venv\Scripts\python -m backend.backup restore ..\private.zip --dest ..\BA-restored

Lệnh kiểm danh mục, hash, JSON, giới hạn 4 GB giải nén, tệp đơn 150 MB và chỉ chấp nhận cấu trúc đã biết. Phục hồi vào thư mục mới ngắt nguồn chia sẻ. Đặt BA_HOME trỏ đến đó, dùng hồ sơ trình duyệt sạch, nhập workspace/browser.json qua Cấu hình hoặc mở ZIP dự án. Xác minh ảnh và quyết định trước khi kết nối. Không đưa backup lên Git.

Rollback khi nguồn còn hoạt động bằng Lịch sử trên máy phát hành. Xác nhận snapshot đúng rồi đồng bộ các máy còn lại. Nếu mất nguồn, khôi phục bản sao nguyên thư mục khi tất cả máy ngừng ghi. Nếu chỉ còn ZIP hiện hành, nhập đường dẫn tuyệt đối chưa tồn tại và tên BA trong Cấu hình, chọn ZIP, bấm Khôi phục ZIP vào đường dẫn mới. Kiểm tra rồi kết nối cả nhóm đến cùng nguồn. Không tiếp tục phát hành ở thư mục cũ.