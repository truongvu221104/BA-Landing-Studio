# BA Landing Studio v0.4.0 · Bổ sung ChatGPT thủ công

Bản làm việc trên nền commit 3880a00. Chưa tạo commit, push hoặc thay đổi số phiên bản. Chạy bản mới tại http://127.0.0.1:8767 trong phiên bàn giao. Cổng 8766 vẫn có backend cũ. Dữ liệu trình duyệt riêng theo cổng.

Đọc [hướng dẫn kết nối](CHATGPT-CONNECTION-GUIDE.md), [lựa chọn provider](AI-PROVIDER-GUIDE.md), [kiến trúc](ARCHITECTURE.md), [các phase](IMPLEMENTATION-PLAN.md), [kết quả kiểm thử](TEST-REPORT.md) và [giới hạn](KNOWN-LIMITATIONS.md).

## Tệp mới

- frontend/modules/ai-core.js, frontend/modules/ai-panel.js, frontend/css/ai.css
- tests/unit/instant_core.py, tests/integration/instant_orders.py, tests/e2e/instant.py
- docs/ai-integration gồm PHASE-00-ASSESSMENT.md, ARCHITECTURE.md, IMPLEMENTATION-PLAN.md, AI-PROVIDER-GUIDE.md, CHATGPT-CONNECTION-GUIDE.md, PROMPT-TEMPLATES.md, RESPONSE-SCHEMAS.md, SECURITY.md, TEST-REPORT.md, KNOWN-LIMITATIONS.md và RELEASE-NOTES.md

## Tệp chỉnh sửa

- ai/ai_service.py, ai/review_tasks.py, ai/vision.py
- backend/app.py, backend/engine.py, backend/knowledge.py
- frontend/index.html, frontend/js/app.js, frontend/modules/order.js, frontend/modules/shared.js, frontend/studio.js
- scripts/run_qa.py, tests/e2e/recovery.py, tests/legacy/studio_flow.js, tests/legacy/test_studio.py

## Chạy và kiểm tra

Cài Python cùng phụ thuộc trong requirements.txt bằng start.bat. Chạy run_qa.bat với Node và Edge để kiểm tra đầy đủ. Chạy run_qa.bat instant_core instant_orders instant để kiểm tra riêng tích hợp. Bài Excel cần ba tệp tại test-data. Không phát hành nội dung thư mục artifacts vì có thể chứa dữ liệu mẫu và ảnh chụp.

## Hoàn tác

1. Dùng Đề xuất đã lưu để trở về bản trước theo bước. Xuất ZIP dự án trước khi đổi bản. ZIP không chứa kho đề xuất, hãy sao chép riêng nội dung cần giữ.
2. Để trở lại mã cũ mà vẫn giữ mọi thay đổi trong workspace, chạy `git worktree add --detach ..\BA-rollback 3880a00`. Kiểm tra bộ dữ liệu mẫu và cấu hình trong thư mục mới. Không xóa .studio hoặc ghi đè kho đồng bộ.
3. Dừng phiên bản cần thay thế sau khi lưu, chạy start.bat trong bản cũ với BA_PORT phù hợp. Dùng đúng hồ sơ trình duyệt và cổng để đọc lại localStorage hoặc nhập ZIP. Không chạy hai server cùng ghi một dự án.
