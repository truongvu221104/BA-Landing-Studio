# Kiểm thử Trợ lý AI — 30/12/2026

## Kết quả

| Phạm vi | PASS | FAIL | BLOCKED | NOT TESTED |
|---|---:|---:|---:|---:|
| Baseline trên nguồn trước sửa | 30 | 1 | 0 | 0 |
| Sau sửa, các nhóm tự động duy nhất | 32 | 0 | 0 | 0 |
| Kiểm tra bổ sung chưa hoàn thành | 0 | 0 | 1 | 6 |

Mỗi nhóm trong bảng dưới là một tác vụ của scripts/run_qa.py, không phải từng assertion. Số sau sửa tổng hợp 31 nhóm của lượt hồi quy và nhóm ai_redesign mới. Các nhóm chạy lại chỉ tính một lần. Bộ hồi quy chạy trên bản sao trong quá trình triển khai. Sau khi tinh chỉnh panel đã chạy lại studio, browser, instant_core, instant_orders, ai_redesign, instant, recovery, workspace và zoom. Sau thay đổi giữ JSON trong RAM đã chạy lại sáu nhóm instant_core, instant_orders, ai_redesign, instant, recovery và workspace. Cuối cùng chạy lại ai_redesign sau khi sửa cách chụp ảnh zoom.

- Baseline ban đầu bị gián đoạn nên chạy lại bằng bản sao nguồn trước sửa. Trong journeys, Change tại 1366 và 1536 px gặp phần tử bị tách khỏi DOM khi cuộn. Server tại 1440 px báo ERR_CONNECTION_TIMED_OUT. Lượt sau sửa qua 30/30 tình huống, chưa kết luận nguyên nhân lỗi nền.
- Tệp JS tĩnh, không có bước bundle. Node kiểm tra cú pháp tất cả JavaScript frontend thành công. Máy chủ tại cổng 8766 trả đúng nội dung ai-panel.js đang có trong workspace.
- BLOCKED gồm một lần quét tự động Impeccable detect. Launcher không xác minh được engine trong cache và không cache được bản tải về, không có JSON kết quả. Đã áp dụng hướng dẫn Operate và kiểm tra giao diện trực tiếp trên Edge.
- NOT TESTED gồm phiên ChatGPT thật, API trả phí thật, Google Drive thật, kiểm toán WCAG thủ công với trình đọc màn hình, bộ soak kéo dài và clipboard Windows thật. Kiểm thử AI dùng dữ liệu giả lập, chặn thao tác mở hội thoại trong thử nghiệm sao chép. Không gửi Order tới ChatGPT.

## Phạm vi xác minh

- T031, T037, T028 cùng bộ mẫu hiện có. Import Excel, JSON, ZIP, nghiệp vụ, thư viện, phục hồi, ảnh, tạo tài liệu và các luồng bảy bước theo test sẵn có.
- Chạy Edge với hồ sơ riêng. Kiểm tra một trường URL, HTTPS, tên miền, link chia sẻ, thông tin đăng nhập, lần lưu đầu, chống tạo lặp, Escape, trả focus, tải lại, khóa model, clipboard bị từ chối, tab bị chặn mô phỏng, mất mạng mô phỏng và không tự gửi.
- Kiểm tra JSON sai, thiếu trường, mã yêu cầu, dự án, phiên bản, bước, nguồn, phản hồi có rào Markdown, nội dung HTML độc hại, luật đã chốt, phản hồi chỉ có cảnh báo, chọn từng mục, chọn tất cả, xóa, khóa, khôi phục, lọc lịch sử và ngắt kết nối. Kiểm tra không lưu prompt hay JSON thô vào active.
- Đo 360 × 800, 768 × 1024, 1024 × 768, 1366 × 768, 1440 × 900 và 1920 × 1080. Không tràn ngang trang hoặc nội dung panel ở mẫu Order. Footer nằm trong viewport. Form cơ bản không cần cuộn ở ba cỡ desktop.
- Zoom trình duyệt 100%, 125%, 150%, 200% trên cửa sổ 1400 × 900, kiểm tra bằng devicePixelRatio. Không nhân chéo mọi mức zoom với mọi viewport. Ảnh Playwright ban đầu bị cắt hoặc trắng ở zoom cao. Đã chuyển sang chụp trực tiếp bề mặt trình duyệt qua CDP, chạy lại và xem ảnh.
- Không ghi nhận pageerror trong bài ai_redesign. Không suy rộng kết quả sang mọi trình duyệt hay môi trường tài khoản thật.

## Nhóm kiểm thử

| Nhóm | Trước | Sau |
|---|---|---|
| orders | PASS | PASS |
| import_browser | PASS | PASS |
| schema | PASS | PASS |
| smoke | PASS | PASS |
| flow | PASS | PASS |
| studio | PASS | PASS |
| browser | PASS | PASS |
| stability | PASS | PASS |
| catalog | PASS | PASS |
| instant_core | PASS | PASS |
| approved_text | PASS | PASS |
| business | PASS | PASS |
| decisions | PASS | PASS |
| output | PASS | PASS |
| reuse | PASS | PASS |
| ai_pipeline | PASS | PASS |
| instant_orders | PASS | PASS |
| mock_ai | PASS | PASS |
| performance | PASS | PASS |
| scope | PASS | PASS |
| shared_library | PASS | PASS |
| startup | PASS | PASS |
| images | PASS | PASS |
| instant | PASS | PASS |
| integrity | PASS | PASS |
| journeys | FAIL | PASS |
| knowledge_cycle | PASS | PASS |
| knowledge_ui | PASS | PASS |
| recovery | PASS | PASS |
| workspace | PASS | PASS |
| zoom | PASS | PASS |
| ai_redesign | Chưa có | PASS |

## Tái hiện

Từ thư mục BA, có thể chạy toàn bộ hoặc nhóm trọng tâm trong PowerShell.

    $env:BA_QA_OUTPUT = 'artifacts/ai-redesign-rerun'
    .\.venv\Scripts\python.exe scripts/run_qa.py
    .\.venv\Scripts\python.exe scripts/run_qa.py instant_core instant_orders instant ai_redesign

Kết quả gốc tại artifacts/ai-redesign-baseline và artifacts/ai-redesign-qa. Lượt bổ sung tại artifacts/ai-redesign-polish, artifacts/ai-redesign-final và artifacts/ai-redesign-zoom. Xem test-results và logs trong từng thư mục. Mỗi suite chạy bằng bản sao tạm.

## Ảnh đối chiếu

Các ảnh thiết lập và panel dùng cùng Order T031. Màn hình cũ hiển thị nhiều trạng thái trong cùng một form, không có bước nâng cao tách riêng.

| Trạng thái | Trước | Sau |
|---|---|---|
| 1024 | [Trước](screenshots/before/1024.png) | [Sau](screenshots/after/1024.png) |
| 1366 | [Trước](screenshots/before/1366.png) | [Sau](screenshots/after/1366.png) |
| 1440 | [Trước](screenshots/before/1440.png) | [Sau](screenshots/after/1440.png) |
| 1920 | [Trước](screenshots/before/1920.png) | [Sau](screenshots/after/1920.png) |
| 360 | [Trước](screenshots/before/360.png) | [Sau](screenshots/after/360.png) |
| 768 | [Trước](screenshots/before/768.png) | [Sau](screenshots/after/768.png) |
| advanced | [Trước](screenshots/before/advanced.png) | [Sau](screenshots/after/advanced.png) |
| error | [Trước](screenshots/before/error.png) | [Sau](screenshots/after/error.png) |
| history | [Trước](screenshots/before/history.png) | [Sau](screenshots/after/history.png) |
| input | [Trước](screenshots/before/input.png) | [Sau](screenshots/after/input.png) |
| notes | [Trước](screenshots/before/notes.png) | [Sau](screenshots/after/notes.png) |
| panel-1024 | [Trước](screenshots/before/panel-1024.png) | [Sau](screenshots/after/panel-1024.png) |
| panel-1366 | [Trước](screenshots/before/panel-1366.png) | [Sau](screenshots/after/panel-1366.png) |
| panel-1440 | [Trước](screenshots/before/panel-1440.png) | [Sau](screenshots/after/panel-1440.png) |
| panel-1920 | [Trước](screenshots/before/panel-1920.png) | [Sau](screenshots/after/panel-1920.png) |
| panel-360 | [Trước](screenshots/before/panel-360.png) | [Sau](screenshots/after/panel-360.png) |
| panel-768 | [Trước](screenshots/before/panel-768.png) | [Sau](screenshots/after/panel-768.png) |
| review | [Trước](screenshots/before/review.png) | [Sau](screenshots/after/review.png) |
| saved | [Trước](screenshots/before/saved.png) | [Sau](screenshots/after/saved.png) |
| waiting | [Trước](screenshots/before/waiting.png) | [Sau](screenshots/after/waiting.png) |
| work | [Trước](screenshots/before/work.png) | [Sau](screenshots/after/work.png) |

Zoom 100% · [Thiết lập](screenshots/after/ai-setup-100.png) · [Panel](screenshots/after/ai-panel-100.png)

Zoom 125% · [Thiết lập](screenshots/after/ai-setup-125.png) · [Panel](screenshots/after/ai-panel-125.png)

Zoom 150% · [Thiết lập](screenshots/after/ai-setup-150.png) · [Panel](screenshots/after/ai-panel-150.png)

Zoom 200% · [Thiết lập](screenshots/after/ai-setup-200.png) · [Panel](screenshots/after/ai-panel-200.png)
