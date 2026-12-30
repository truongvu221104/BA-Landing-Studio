# Hồi quy 0.3.1
Lần đầu 5/6 nhóm cũ đạt, browser thất bại ở assertion khung. Xem baseline.json và baseline-browser.log. Khi nhập mô tả, canvas đã cuộn khỏi màn hình. Test mới cuộn vào vùng nhìn thấy và vẫn giữ assertion. test.py --browser chọn đúng tab xuất thứ bảy và Edge. Luồng ảnh dài đặt lại vị trí cuộn trong stage. Khi kiểm tra Server lần hai, ứng dụng chặn thiếu hai ngày đúng yêu cầu. Fixture sau đó nhập ngày giả lập tại Order.

Kiểm tra cổng bận phát hiện WinError 10013 ngoài mã 10048. Đã thử lại với cổng tạm bị chiếm. Trong lúc sửa đọc nền tảng, bộ test phát hiện lỗi dòng đơn và nhận nhầm cờ 0. Đã thêm hồi quy cho cờ bỏ chọn.

Chạy lại bằng run_qa.bat. Kết quả nhóm cuối trong artifacts/test-results/suite.json, bản giải nén ở clean.json. Các thử nghiệm dùng bản sao mã test có cổng riêng, giữ nguyên mã runtime. Mọi bảng kết quả dùng trạng thái cuối. Các lần thất bại trước được giữ làm bằng chứng điều tra.
