# Dữ liệu riêng
BA_HOME mặc định là .studio. Nên chọn thư mục riêng, nằm ngoài mã nguồn và thư mục đồng bộ. Một BA dùng một hồ sơ trình duyệt và một cổng ổn định.

```
BA_HOME/
  <sha256>.png, .image, .json    ảnh, ảnh Excel, cache Vision
  workspace/browser.json         bản sao gần đây của các khóa trình duyệt
  backups/browser/               bản sao theo hash
  backups/legacy/                bản sao ảnh cũ khi đổi nơi lưu
  orders/                        XLSX đã đọc
  drafts/ exports/               DOCX đã sinh
  documents/                     registry, bản cuối, bản đầu, tham chiếu, cache AI
  pending-contributions/         từng đề xuất riêng
  library-cache/                 manifest, objects, versions
  sharing.json last-sync.json sync.log
```

LocalStorage còn là nơi chỉnh sửa chính. Dữ liệu dự án, phân tích và form nằm chung trong order. previous giữ dự án trước. custom và screenLibrary là mẫu cá nhân. Tự sao lưu sau 1,5 giây không thao tác, có thể chưa ghi kịp nếu đóng tab. Không tự động mở bản sao của người khác khi đổi hồ sơ. Có thể nhập workspace/browser.json từ Cấu hình. Bản sao tăng theo lịch sử, cần kiểm tra dung lượng.

Khóa AI chỉ lấy từ môi trường tiến trình. Dữ liệu lưu đĩa không được ứng dụng mã hóa. Dùng quyền tài khoản hệ điều hành và ổ đĩa nội bộ được công ty bảo vệ.