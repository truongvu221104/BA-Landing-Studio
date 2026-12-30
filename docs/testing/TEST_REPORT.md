# Kết quả ngày 30/12/2026
Windows, Python 3.12.14, Node 22.18.0, python-docx 1.2.0, Playwright với Edge. Bộ QA dùng bản sao tạm, không chạy các script ghi mẫu trên thư mục chính.

| Đợt | Kết quả thực tế | Bằng chứng cục bộ |
|---|---|---|
| Bộ cũ tại lúc bắt đầu QA | 25/25 nhóm qua, bao gồm 30 lượt journeys | artifacts/v0.4.0/test-results/suite.json và logs/journeys.log |
| Hồi quy có thư viện | 23/23 nhóm qua | artifacts/shared-final/test-results/orders-targeted.json |
| Xác minh sau thay đổi schema | 9/9 nhóm qua | artifacts/shared-verify/test-results/shared_library-targeted.json |
| Lần cuối chạy chức năng mới | shared_library 11/11 qua, knowledge_cycle và knowledge_ui qua | artifacts/shared-check/logs và test-results/shared_library-targeted.json |

Không cộng dồn các lần chạy. Lần chạy mock_ai độc lập từng thất bại do bổ sung vh vào bản đã xác nhận. Sau sửa, mock_ai và ai_pipeline đều qua. Khi thay import * bằng tên cụ thể, thư viện từng lỗi thiếu validate rồi os. Đã sửa, thêm kiểm tra Edge chờ tự đồng bộ và bắt lỗi HTTP. Ba nhóm mới qua trong cùng lượt cuối. Xem [hồi quy](REGRESSION_REPORT.md).

| Tình huống | Bằng chứng và giới hạn |
|---|---|
| 01–02 | 4 Service với thư mục riêng cùng manifest và nội dung. Sau publish từng máy kiểm bản sao và số object tải thêm. |
| 03–04 | Đổi tên thư mục nguồn, lưu cục bộ, kết nối lại. Gửi đồng thời từ 2 luồng, kiểm Pending, Published và Conflict, thử chiếm khóa lần hai. |
| 05 | Chặn theo hash và mã dự án cùng phiên bản. Không mô phỏng hai người bấm đúng cùng mili giây. |
| 06 | Sửa byte object trước khi máy mới đồng bộ. Từ chối và giữ cache cũ. |
| 07–08 | Ép OSError trước commit, mở lại cache và thử lại. Chưa thử ngắt điện thật. |
| 09–10 | Registry máy khác rỗng, dự án đã xác nhận giữ bản chụp và số phiên bản. |
| 11 | Rollback v3 về nội dung v2 thành v4, máy khác đọc lại. Xuất ZIP, khôi phục cache và tạo nguồn mới từ ZIP. |
| 12 | Sao chép ảnh cũ theo hash hai lần, kiểm bản sao. Backup workspace, check, restore sang thư mục mới. Không đụng dữ liệu thật của người dùng. |
| 13 | Mock timeout, HTTP 429, JSON thiếu hoặc sai nguồn, retry và cache. Không có phép đo độ chính xác AI thật. |
| 14 | ZIP sai đường dẫn, thành phần VBA, sai loại, dữ liệu giống chỉ thị, kiểm khóa giả. Xem [an toàn](SECURITY_REPORT.md). |

knowledge_cycle dùng XLSX tạo bằng openpyxl, mock phân tích Order, xác nhận form bằng code, ảnh PNG thật với Vision mock, Word cuối có chữ ký màn hình, chỉnh sửa bằng python-docx thay cho Lark, so sánh, AI mock trích nguồn, duyệt và phát hành, BA2 mở Order mới. knowledge_ui thao tác trình duyệt với HTTP thật, duyệt thủ công, đính kèm DOCX, tải lại đúng byte, đồng bộ, mở Excel và reload.

Chưa nghiệm thu trên SMB, Cloud, bốn máy vật lý, dịch vụ AI, Lark hoặc hồ sơ BA sản xuất. Không đánh dấu đạt Definition of Done cho các phần này.