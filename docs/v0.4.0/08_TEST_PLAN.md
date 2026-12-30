# Kế hoạch kiểm thử

Dùng .venv\Scripts\python.exe run_qa.py, không truyền tên nhóm cho lượt đầy đủ. Đặt BA_QA_OUTPUT đến thư mục mới nếu cần giữ bằng chứng cũ. Dữ liệu chuẩn gồm ba workbook nội bộ, mẫu Server, Sinh nhật và ZIP mở lại. Runner tạo thư mục mới mỗi lần. Test mock dùng khóa giả. Không gửi Order tới dịch vụ AI thật.

Các tầng kiểm tra gồm Python, Node VM, HTTP, Edge, kiểm tra nội dung DOCX, ZIP và ảnh. Xem thêm tests/e2e/workspace.py. Chụp màn hình ở 1280×720, 1366×768, 1440×900, 1536×864, 1920×1080 và 2560×1440. Bài zoom riêng chạy 80%, 100%, 125% và 150% trên màn hình Giao diện.

Dựng bản demo bằng .venv\Scripts\python.exe tests/package.py. Chạy artifacts/v0.4.0/verify_release.py tại gốc để giải nén và khởi động bằng start.bat. Không lấy dữ liệu demo làm bằng chứng chốt nghiệp vụ.
