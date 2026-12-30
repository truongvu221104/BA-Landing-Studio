# Ca kiểm thử bổ sung

| Mã | Thao tác | Kết quả mong đợi | Nguồn |
|---|---|---|---|
| UI01 | Tải đủ bốn độ đậm có chữ tiếng Việt | Font sẵn sàng, không có lỗi mạng | workspace |
| UI02 | Đổi tên và Escape | Tên cũ còn nguyên | workspace |
| XL01 | C3 bằng 0, D3 là Tiêu đề, E3 bằng 1 | Có nhãn chọn, không biến STT thành cờ | workspace |
| XL02 | Hàng số lượng chứa 0 và 1 | Không có cờ | workspace |
| XL03 | Mở vùng B1:D1, nhảy đến F122 | Ba cột gộp và ô đúng giá trị | workspace |
| XL04 | Nhập ảnh nhúng rồi lưu ZIP | Ảnh mở được, dữ liệu không đổi khi nhập ZIP | workspace |
| BA01 | Thêm, loại và khôi phục chức năng | Có UID, trạng thái thay đổi đúng | workspace |
| BA02 | Chọn một mẫu, mở bản xem trước và Escape | Hộp thoại đóng, không gọi AI | workspace |
| BA03 | Sửa rồi hoàn tác tên T031 | Giá trị trở về original | audit_ui.py |
| XL05 | Tìm không dấu trên bảng 5.001 hàng | DOM tối đa 60 hàng dữ liệu | audit_ui.py |
| PK01 | Giải nén, nhập demo, liên kết, xuất Word và ZIP | Đọc lại DOCX và khớp dự án khi mở lại | verify_release.py |

Các bài cũ còn kiểm tra dữ liệu sai schema, thiếu ảnh, hai tab, quota, lịch sử, trường điều kiện và nội dung sinh lại. Chi tiết từng nhóm nằm trong logs của lượt tương ứng.
