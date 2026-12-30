# Phạm vi và cách chạy kiểm thử
Windows, Python 3.12.14, Node 22.18.0, Playwright 1.66 và Edge. Dùng run_qa.bat trong thư mục BA. Biến BA_DATA trỏ tới test-data nếu không nằm cạnh ứng dụng. Thư mục chạy có tên tiếng Việt, cổng tạm và môi trường con không mang khóa OpenAI. Chỉ đổi tên bản sao Excel để test.py nhận đúng mẫu. Không chạy seed.py trên dữ liệu thật.

Mỗi dòng TC tương ứng một nhóm kiểm thử có mục tiêu riêng. Tách sáu hành trình trong journeys.py. Không cộng từng assertion hoặc lần chạy lại. Báo cáo tổng hợp dùng lần cuối. Các bước chưa tự động hóa ghi riêng, tỷ lệ nhóm không đo độ phủ từng gạch đầu dòng.

## Thử tay trước khi phát hành
1. Sao lưu ZIP. Chạy start.bat từ bản sạch. Đối chiếu địa chỉ in ra, kiểm tra mở lại khi mất mạng. Nếu cổng đổi, nhập ZIP đã lưu.
2. Mở ba XLSX thật lần lượt. Kiểm tra các ô nêu ở 05. Không chọn thông số từ dự án cũ trước khi đối chiếu số ngày, quà, ngày hết hạn và phạm vi.
3. Chuyển Nạp tích lũy sang Đúng mệnh giá, chọn Khác rồi nhập văn bản. Kiểm tra nội dung tạo lại và phần BA viết tay. Ghi tên nguồn ở VH, xác nhận hai gói và kiểm tra bảng.
4. Review từng US. Thêm giao diện PC và Mobile, dán trực tiếp bằng Ctrl+V. Kéo khung ở góc, thay ảnh và thử gộp. So sánh ảnh, dòng khóa và liên kết trước và sau mở lại ZIP trên máy sạch.
5. Chạy AI thật chỉ khi có phê duyệt. Kiểm tra thủ công chữ nhỏ, hai nút trùng nhãn, sáu ô quà cho bảy ngày và hành vi chưa rõ. Đối chiếu chi phí đơn giá đã được cấp.
6. Thử xuất khi còn câu hỏi rồi sau khi đã duyệt. Kiểm tra từng trang bản chính thức, đối chiếu BR và AC với xác nhận gốc. Dừng phát hành nếu còn số liệu mẫu, tham chiếu đổi đích hoặc dữ liệu chờ VH.
