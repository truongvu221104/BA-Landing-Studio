# Kiểm tra giao diện bằng Edge
Bằng chứng ở artifacts/logs/browser.log, images.log, recovery.log và journeys.log. Trace khi lỗi nằm trong artifacts/traces. Ảnh mang hậu tố failure phản ánh lần thử trước.

- Chạy đề xuất từ US, thêm, sao chép, tách, xóa, nhập ZIP, duyệt lại khi thay ảnh. Chụp màn hình Order, VH, cấu hình, review, canvas và xuất cho từng hành trình. T031 dùng ảnh nhúng XLSX và Server dùng ảnh DOCM. Một số ảnh đơn sắc để đo tọa độ.
- Thử PNG trong suốt dài, JPG 3600×2200, JPEG, WebP, nhiều tệp, ảnh trùng, ảnh lỗi và quá 16 MB. Đã thử sự kiện drop và paste tổng hợp trên trình duyệt, chưa dùng clipboard hệ điều hành. Vẽ, di chuyển khi zoom, cắt bản sao, thay đổi thứ tự, khóa và khôi phục vị trí sau tải lại.
- Trang giao diện không tràn ngang tại 1920, 1536, 1366, 1280, 820 và 390 px trong phép đo images.py. Chưa kiểm tra mọi nút trên mọi kích thước. Sáu kịch bản được phân bổ trên bốn độ phân giải desktop.
- Phần chưa đầy đủ gồm gộp nhiều màn hình với khung chồng nhau, từng loại rewrite, PC/Mobile cùng một dòng và thao tác đổi tab khi API chậm. Với thay ảnh, khung cũ được bỏ và đánh dấu cần kiểm tra. ZIP bảo toàn nội dung trạng thái hiện hành cùng ảnh lịch sử, không phục hồi riêng snapshot khung V1.
