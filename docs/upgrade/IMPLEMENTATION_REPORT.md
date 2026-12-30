# 0.4.0 – Shared Knowledge Edition
Ngày 30/12/2026. Bản nội bộ đã chạy thử cục bộ. Chưa đủ điều kiện nghiệm thu toàn bộ trên môi trường công ty.

## Phạm vi theo phase

| Phase | Kết quả |
|---|---|
| 00 | Kiểm kê module và luồng chính, kế hoạch và chuyển dữ liệu. Chưa xác minh từng dòng mã và trạng thái mọi hồ sơ người dùng. |
| 01–02 | BA_HOME, workspace cá nhân, Folder, object theo hash, manifest, snapshot, ZIP và phân tách đóng góp. |
| 03 | Đồng bộ tăng dần, thử lại, cache, tự đồng bộ, trạng thái đang xử lý và log. Cần thử mạng thật. |
| 04–06 | Registry DOCX và tệp liên quan, so sánh, đề xuất, chỉnh sửa, duyệt nhiều mục, nguồn, trùng và biến thể. Chưa kiểm đủ mọi kiểu xuất Lark. |
| 07 | Hàng đợi, inbox, duyệt theo hash, khóa, phát hành, rollback. Cần xác nhận ACL, tính nguyên tử SMB và quy trình Cloud một máy. |
| 08–09 | Câu hỏi theo nhóm, tiêu chí chia sẻ, checklist bổ sung theo yêu cầu, điều kiện, lọc, các kiểu trường và xác nhận. Đối chiếu màn hình theo quy tắc giới hạn. |
| 10–11 | Đối chiếu cấu trúc và tác vụ gợi ý AI có schema, đếm lần gọi và token. Order vẫn gom một số bước vào một yêu cầu. Sinh Word theo rule. Chưa đo chất lượng dịch vụ thật. |
| 12 | Tám màn hình dùng chung, truy cập mẫu cá nhân, thông báo lỗi và xác nhận. Một số chi tiết kỹ thuật hiển thị JSON, tiến độ đồng bộ chỉ hiển thị trạng thái. |
| 13 | Backup trình duyệt, ZIP thư viện và tiện ích backup workspace. Đã thử chuyển dữ liệu tổng hợp, chưa chạy trên máy BA thật. |
| 14 | Xem [báo cáo QA](../testing/TEST_REPORT.md). Chưa có thử nghiệm live bên ngoài. |
| 15 | README, CHANGELOG, phiên bản, cấu hình, tài liệu kiến trúc, hướng dẫn và kết quả. Không push Git hay phát hành gói ra ngoài. |

## Kiến trúc và thay đổi
Trước nâng cấp dùng local HTTP, LocalStorage, mẫu JSON và ảnh .studio. Nay giữ nền tảng đó cùng bản sao ngoài source, thư viện chung kiểm soát bởi manifest và hàng đợi riêng. Xem [kiểm kê](SOURCE_AUDIT.md), [sơ đồ thành phần](../architecture/SYSTEM_ARCHITECTURE.md), [cấu trúc dữ liệu](../architecture/STORAGE_ARCHITECTURE.md), [thư mục chung](../architecture/SHARED_LIBRARY_ARCHITECTURE.md), [đồng bộ](../architecture/SYNC_PROTOCOL.md) và [schema](../architecture/KNOWLEDGE_SCHEMA.md).

Tạo backend/storage.py, shared.py, knowledge.py, reference.py, backup.py, ai/review_tasks.py, frontend/modules/shared.js, tests/integration/shared_library.py, tests/e2e/knowledge_cycle.py và knowledge_ui.py. Chỉnh backend/app.py, engine.py, studio.py, validation.py, ai/ai_service.py, prompts.py, frontend/index.html, js/app.js, dynamic-form.js, studio.js, css/global.css, scripts/run_qa.py, requirements.txt, start.bat, config/config.example và .gitignore. Giữ data, mẫu cá nhân và schema 1.0. Không tự chuyển tài liệu nội bộ lên nguồn chung.

## Vận hành
Chạy start.bat tại BA với Python 3.12. Xem [cài đặt](../guides/INSTALLATION_GUIDE.md) và [migration](DATA_MIGRATION_PLAN.md). Một BA khởi tạo ngoài source và BA_HOME, ba người còn lại kết nối cùng nguồn theo [hướng dẫn](../guides/SHARED_LIBRARY_SETUP.md).

[Order đến Lark](../guides/BA_USER_GUIDE.md) → [nhập bản cuối, review và xuất bản](../guides/KNOWLEDGE_CONTRIBUTION_GUIDE.md) → đồng bộ trước Order mới. Xem [sao lưu](../guides/BACKUP_RESTORE_GUIDE.md) và [xử lý sự cố](../guides/TROUBLESHOOTING.md).

## Giới hạn khi triển khai
Tệp đính kèm Order và tham chiếu bổ sung ở registry lưu riêng, chưa đối chiếu toàn bộ tự động. Không OCR ảnh DOCX. Đối chiếu theo văn bản, mã và nhóm có thể nhầm ngữ nghĩa. Prompt và mẫu tài liệu chia sẻ là mục tham chiếu, không tự chạy. Dữ liệu trình duyệt vẫn gắn cổng và hồ sơ. Đồng bộ không bảo đảm ngắt ngay I/O mạng đang chờ. Không có xác thực tập trung. Cần chạy thử quyền, mất mạng, khóa, phục hồi nguồn và duyệt trên tài liệu đã được cho phép trước khi đưa vào vận hành.