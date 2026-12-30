# Xem nguồn Excel

- Xem nghiệp vụ dùng hàng có dữ liệu, giữ xuống dòng, nhận dạng tiêu đề, cặp cờ và nhãn ở cột liền kề. Với bố cục A là STT và B là tiêu đề Thành phần, việc nhận dạng bắt đầu sau cột B. Cột của hàng kế tiếp chỉ kế thừa trong khối liền kề. Giá trị định lượng cần đối chiếu trong lưới gốc.
- Có thể hiện lại dòng hướng dẫn đã ẩn. Các bảng nghiệp vụ được backend nhận biết có thể mở ở Tổng quan. Bảng xác suất hiển thị tổng, không sửa dữ liệu.
- Xem Excel gốc giữ vị trí ô trống và vùng gộp trong trang, tối đa 60 hàng và 30 cột một lần. Chọn ô để sao chép. Chỉ mở liên kết HTTP hoặc HTTPS. Phạm vi này không tái tạo định dạng in hay thực thi công thức Excel.
- Tìm kiếm bỏ dấu trên bản hiển thị và đợi 350 ms sau lần gõ cuối. Tìm toàn workbook liệt kê tối đa 50 liên kết đầu, vẫn hiển thị số kết quả. Thu hẹp từ khóa để tìm thêm.
- Ảnh hỗ trợ qua openpyxl và Pillow. Mã ảnh trỏ đến .studio. Ảnh nhỏ tạo khi được yêu cầu. ZIP lưu ảnh Excel trong excel/ theo mã băm. Ảnh thiếu sẽ chặn đóng gói để tránh mất dữ liệu. Với JSON đã chuyển máy cần mở ZIP hoặc lấy lại bản gốc.
