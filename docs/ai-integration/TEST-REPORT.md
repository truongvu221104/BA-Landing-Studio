# Kiểm thử ngày 30/12/2026

## Cách đếm

Đơn vị là một nhóm do scripts/run_qa.py chạy, không phải từng assertion. Baseline 28 PASS, 0 FAIL, 0 BLOCKED trong artifacts/v0.4.0/test-results/suite.json. Ba nhóm mới là instant_core, instant_orders và instant. Báo cáo sau nâng cấp tổng hợp nhiều lần chạy trên các bản sao trong quá trình sửa. Không có lần chạy duy nhất bao phủ toàn bộ thay đổi cuối cùng.

| Nhóm yêu cầu | Bằng chứng và trạng thái |
|---|---|
|1. Provider|PASS cục bộ. Lưu, tải lại, mặc định thủ công, ngắt, chặn API không được phép. Vision và API dùng mock|
|2. Strict|PASS chặn xác nhận gửi khi BA chưa đánh dấu và không tự gửi. NOT SUPPORTED đọc model, đổi mode hay theo dõi giữa phiên|
|3. Order|PASS đọc ba Excel thật, nguồn sheet, dòng, tọa độ, giới hạn prompt. T031 10 sheet 18 chức năng, T037 4 sheet 10 chức năng, T028 4 sheet 9 chức năng. Đây là số đo, không dùng làm hằng kiểm thử|
|4. Bảy bước|PASS trên Edge với phản hồi mẫu, kiểm tra không đổi Order. Luồng không AI qua journeys, xem chi tiết chạy lại|
|5. JSON|PASS kiểm tra ID, phiên bản, kiểu, enum, nguồn, quote, trùng, văn bản HTML, luật đã chốt, lỗi thời, lưu từng mục, tất cả, từ chối, khóa và hoàn tác|
|6. Hồi quy|Kiểm tra Excel, JSON, ZIP, lưu cục bộ, khôi phục, thư viện, mô phỏng đồng bộ, ảnh, Word và bố cục. Google Drive thật NOT TESTED|
|7. ChatGPT thật|BLOCKED 1 kịch bản vì chưa có URL hội thoại và chưa có kênh xác minh. Không gửi dữ liệu. Không xác nhận GPT-6.2 Sol Instant|

## Kết quả chi tiết

- Kiểm tra Python compileall, node --check, git diff --check đạt. Dự án không có bước đóng gói frontend bắt buộc. Edge 159 tải trang 8767, hiển thị đúng Project, model yêu cầu và API tắt. POST /ai thiếu opt-in trả 403.
- artifacts/ai-after ghi nhận lỗi studio và browser do mock Vision chưa chọn API. Đã sửa thiết lập test và chạy lại đạt. journeys đạt 29/30 kịch bản ban đầu. T031 ở 1536 px báo ERR_CONNECTION_TIMED_OUT khi tải tài nguyên, các POST xuất Word trả 200. Chạy lại với QA_WIDTH=1536 trong artifacts/ai-1536.
- artifacts/ai-final chạy 29 nhóm, trừ journeys và instant_orders. images và integrity timeout 6 giây. Cả hai chạy lại PASS trong artifacts/ai-repeat, không tăng giới hạn.
- artifacts/ai-release chạy lại instant_core, instant_orders, instant, recovery, workspace, zoom đều PASS. Màn hình AI được thử ở 390 px. openpyxl cảnh báo một tên sheet dài quá 31 ký tự, vẫn đọc được.
- Không kiểm thử API trả phí thật, clipboard hệ điều hành, soak dài hoặc tài khoản Google Drive thật. Không tính các mục này vào số PASS.

## Kiểm thử thủ công

Làm theo CHATGPT-CONNECTION-GUIDE.md. Thử URL sai tên miền, model không xác minh và dữ liệu JSON thiếu trường. Kiểm tra không có lệnh gọi API. Tạo yêu cầu, đóng tab, mở lại và kiểm tra mã không đổi. Sửa Order trước khi áp dụng và kiểm tra trạng thái hết hiệu lực. Thử hai tab, hủy yêu cầu, tạo lại và dán phản hồi cũ. Xác nhận không có cập nhật chéo. Lưu đề xuất hợp lệ sau khi duyệt, hoàn tác rồi so sánh Order và file Word.

## Tổng hợp sau khi chạy lại

Cả 6 kịch bản chiều rộng 1536 px PASS khi chạy lại, bao gồm T031. Tổng hợp 31 nhóm cục bộ PASS, 0 FAIL còn lại, 0 BLOCKED cục bộ. Ngoài bộ cục bộ có 1 kịch bản ChatGPT thật BLOCKED. Chưa loại trừ hoàn toàn khả năng timeout khi chạy nhiều bộ đồng thời.
