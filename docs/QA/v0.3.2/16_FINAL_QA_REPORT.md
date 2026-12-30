# BA Landing Studio • NOT READY

Thiếu bằng chứng nghiệm thu bắt buộc. Gói RC1 dùng để kiểm thử nội bộ. Chưa triển khai.

1. Trạng thái **NOT READY** theo mục 6.
2. Đã sửa trực tiếp tại D:\Downloads\BA-Landing-Studio-v0.3.0\BA.
3. 0.3.1 → 0.3.2-rc1. Nhánh SQLite giữ nguyên.
4. Có 90 ca và nhóm kiểm thử trong 03_TEST_CASES.xlsx.
5. PASS 86, FAIL 0, BLOCKED 3, SKIPPED 1.
6. Đã thực thi 86/90 dòng RTM (95.6%). Mẫu số là các kiểm tra đã ánh xạ. Chưa xác định tỷ lệ bao phủ toàn bộ yêu cầu chi tiết.
7. 22 lỗi ghi nhận gồm P0 0, P1 8, P2 13, P3 1.
8. Bảng dưới liệt kê từng lỗi, chi tiết tại 04_BUG_REPORT.xlsx.
9. Còn 0 lỗi mở trong bảng. Chưa có bằng chứng đầy đủ cho AI, Vision, VH và soát chữ toàn bộ Word. Cần rà các AC chung chung và trang ít nội dung.
10. P95 chuyển tab 51.24 → 43.49 ms, lưu 256.83 → 154.25 ms, sinh lại 190.81 → 67.36 ms. Word 100 US 10639.85 → 10238.83 ms. Xem 11_PERFORMANCE_REPORT.
11. 25/25 tình huống xung đột và 6/6 cặp tái sử dụng đạt trong phạm vi mô phỏng. Khác và lưu quyết định VH được kiểm bằng dữ liệu QA.
12. Mock đạt. I04, I05 bị chặn do thiếu quyền gửi dữ liệu và ngân sách.
13. 63 Word, 1347 trang, 30 ZIP đối chiếu. Xem giới hạn ở 10_WORD_EXPORT_REPORT.
14. 24/24 tổ hợp bắt buộc và 6/6 bổ sung đạt. Xem 09_UI_UX_REPORT.
15. Kiểm tra dài PASS, 3604.3 s, CPU tích lũy chênh 79.17 s, RAM đầu / cao nhất đã lấy mẫu / cuối 678.2 / 784.7 / 692.6 MiB. Phiên bắt đầu trước sửa Word và nhãn demo. Xem 12_STABILITY_REPORT.
16. Tệp thay đổi hoặc mới theo manifest gồm ai_service.py, app.py, CHANGELOG.md, config.example, configuration.py, document_generator.py, dynamic-form.js, engine.py, index.html, quality.py, README.md, requirements.txt, run_qa.py, studio.js, studio.py, tests/check_documents.py, tests/clipboard_windows.py, tests/e2e/integrity.py, tests/e2e/journeys.py, tests/e2e/zoom.py, tests/integration/ai_pipeline.py, tests/integration/scope.py, tests/package.py, tests/regression/approved_text.py, tests/regression/decisions.py, tests/regression/output.py, tests/regression/reuse.py, tests/render.ps1, tests/report_032.py, tests/reuse.js, tests/stability.py, tests/tables.mjs, tests/trace_documents.py, tests/word_layout.py, vision.py.
17. [Bằng chứng nội bộ](../../../artifacts/v0.3.2/final/) và [kết quả gói sạch](../../../artifacts/v0.3.2/test-results/clean.json). Không gửi kèm dữ liệu nội bộ khi chia sẻ ZIP.
18. [Gói RC1](../../../BA-Landing-Studio-v0.3.2-rc1.zip) đạt 8/8 nhóm trong môi trường mới. SHA-256 trong 15_RELEASE_CHECKLIST.
19. Giải nén riêng trên Windows, cài Python 3.11 hoặc 3.12 và chạy start.bat. Mở địa chỉ hiển thị, nhập samples/Demo.xlsx, đối chiếu, cấu hình, xác nhận VH, thêm UI, kiểm cảnh báo và xuất Word. Lưu ZIP kèm ảnh. Xem [README](../../../README.md).
20. BA/VH xác nhận nguồn lượt T031, lịch và giới hạn quà, các ngoại lệ, thay đổi sau duyệt, tài liệu Mùa Đông gốc và nội dung US/AC/BR. Chủ dữ liệu cần duyệt phạm vi API và ngân sách trước thử thật.

|Lỗi|Mức|Trước sửa|Xử lý|Retest|
|---|---|---|---|---|
|B01|P2|Thiếu thông báo cụ thể về bỏ lỡ|Thêm BLOCKER • Điểm danh • Cần chốt xử lý khi bỏ lỡ một ngày|PASS|
|B02|P2|Thiếu thông báo cụ thể về mỗi ngày|Thêm WARNING • Điểm danh • Đối chiếu nhiều lần với giới hạn Một lần mỗi ngày|PASS|
|B03|P2|Thiếu thông báo cụ thể về tự động|Thêm WARNING • Điểm danh • Có cả tự động và bấm nhận. Kiểm tra cách nhận.|PASS|
|B04|P2|Thiếu thông báo cụ thể về thiếu phần thưởng|Thêm WARNING • Điểm danh • Thiếu phần thưởng hoặc chưa xác định hình thức.|PASS|
|B05|P2|Thiếu thông báo cụ thể về số lượng|Thêm WARNING • Điểm danh • Cần xác nhận số lượng quà giới hạn.|PASS|
|B06|P1|Thiếu thông báo cụ thể về mốc VIP không hợp lệ|Thêm BLOCKER • Mốc VIP không hợp lệ • A|PASS|
|B07|P1|Thiếu thông báo cụ thể về tăng dần|Thêm BLOCKER • Điều kiện VIP phải tăng dần • B|PASS|
|B08|P1|Thiếu thông báo cụ thể về trùng mệnh giá|Thêm BLOCKER • Trùng mệnh giá nhưng khác lượt • B|PASS|
|B09|P2|Thiếu thông báo cụ thể về mệnh giá tham chiếu|Thêm WARNING • Nạp đúng gói • Mệnh giá tham chiếu không có trong bảng Order.|PASS|
|B10|P2|Thiếu thông báo cụ thể về nguồn lượt|Thêm WARNING • Quay thưởng • Chưa thấy nguồn lượt. Kiểm tra nhiệm vụ hoặc điều kiện cấp lượt.|PASS|
|B11|P2|Thiếu thông báo cụ thể về nhiều lần|Thêm WARNING • Nạp đúng gói • Đối chiếu nhiều lần với giới hạn Một lần trong sự kiện|PASS|
|B12|P2|Thiếu thông báo cụ thể về nguồn máy chủ|Thêm WARNING • Đăng ký nhân vật • Xác nhận nguồn máy chủ.|PASS|
|B13|P2|Thiếu thông báo cụ thể về nhân vật|Thêm WARNING • Đăng ký nhân vật • Xác nhận quan hệ nhân vật với tài khoản và máy chủ.|PASS|
|B14|P2|Thiếu thông báo cụ thể về AC và BR|Thêm WARNING • Điểm danh • AC và BR khác nhau về nhận bù.|PASS|
|B15|P1|Áp nhầm tham chiếu|Đối chiếu tên, loại và dữ liệu mẫu đã lưu|PASS|
|B16|P1|Mang sang dữ liệu nguồn trong cả 6 cặp|Chỉ liên kết mặc định, chọn phần và sửa trước|PASS|
|B17|P1|Không phát hiện dữ liệu cũ|Đối chiếu nội dung sinh và nguồn|PASS|
|B18|P1|Word vẫn ghi 14 ngày tại Cấu hình|Tách đoạn nguồn khỏi quyết định|PASS|
|B19|P2|Dừng ngay, chưa dùng cache Order|Giới hạn retry và khóa cache theo nội dung|PASS|
|B20|P1|Thay dự án hiện hành trước khi biết cấu trúc sai|Kiểm schema và kiểm dòng UI trước import|PASS|
|B21|P2|Timeout tìm nút mẫu|Đặt thông báo demo ngoài nút|PASS|
|B22|P3|STT và mã nguồn bị ngắt giữa từ|Tăng độ rộng và giảm cỡ chữ mã nguồn|PASS|

Các đường dẫn bằng chứng tính từ [artifacts/v0.3.2](../../../artifacts/v0.3.2/).
