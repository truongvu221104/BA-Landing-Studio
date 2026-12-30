# BA Landing Studio — Trợ lý AI

30/12/2026 · Bàn giao tại workspace, chưa commit hoặc push.

Popup cũ rộng 940 px, các tùy chọn kỹ thuật và nút ngang hàng che Order, hàng lưu có thể bị khuất. Giao diện mới dành một ô nhập cho hội thoại, tóm tắt các mặc định, gom phần nâng cao và mở lại yêu cầu sau thiết lập. Trên desktop đủ rộng, BA có thể xem nguồn và kết quả cạnh nhau. Lịch sử có bộ lọc và tab đề xuất theo phiên bản.

[Trước](screenshots/before/1366.png) · [Sau](screenshots/after/1366.png) · [Panel](screenshots/after/work.png) · [Rà soát](screenshots/after/review.png) · [Kết quả kiểm thử](TEST-REPORT.md)

## Chạy ứng dụng

Tại thư mục BA trong PowerShell, dùng phiên đang chạy ở [127.0.0.1:8766](http://127.0.0.1:8766). Tải lại trang để nạp JavaScript mới. Nếu máy chủ đã dừng, chạy hai lệnh sau.

    $env:BA_PORT = '8766'
    .\start.bat

Kiểm tra cổng được in ra. Cổng hoặc hồ sơ khác sẽ có kho lưu trữ trình duyệt riêng.

## Sử dụng

Chọn **Phân tích thêm với AI**. Lần đầu lưu đường dẫn riêng của hội thoại trong App_BA_Landing. Đối chiếu GPT-6.2 Sol và Instant, sao chép prompt, tự gửi, nhập JSON và duyệt các mục hợp lệ. Xem [hướng dẫn](USER-FLOW.md), [giới hạn](KNOWN-LIMITATIONS.md) và [thành phần](UI-COMPONENTS.md).

## Hoàn tác riêng đợt này

1. Đóng tab sau khi lưu công việc. Sao lưu các thay đổi phát sinh sau bàn giao.
2. Đối chiếu từng tệp với bản sao trong .backup/ai-original ở máy này. Khôi phục đúng các tệp frontend/index.html, frontend/modules/order.js, frontend/modules/ai-panel.js, frontend/css/ai.css và tests/e2e/instant.py từ cùng đường dẫn tương đối. Nếu có chỉnh sửa mới, ghép lại theo từng đoạn.
3. Tách tests/e2e/ai_redesign.py và docs/ai-ui-redesign khỏi workspace nếu cần trở về bộ mã cũ. Không reset toàn bộ Git vì nhiều tệp gốc chưa commit.
4. Mở lại đúng địa chỉ, tải lại trang. Giữ nguyên localStorage, .studio và thư viện. Không cần hạ cấp schema hoặc di chuyển Order.

## Tài liệu

- [Khảo sát](PHASE-00-ASSESSMENT.md)
- [Quyết định UX](UX-DESIGN-BRIEF.md)
- [Kết quả từng phase](IMPLEMENTATION-PLAN.md)
- [Quy ước giao diện](DESIGN-TOKENS.md)
