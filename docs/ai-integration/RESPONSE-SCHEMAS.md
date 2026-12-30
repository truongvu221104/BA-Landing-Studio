# Hợp đồng JSON 1.0

Phản hồi phải có đúng schemaVersion, requestId, projectId, orderVersion, step theo prompt, status bằng success, data chứa items và ba mảng chuỗi duy nhất warnings, unresolvedQuestions, references. Chỉ dùng mã nguồn trong prompt. Nếu không có mục thì phải có cảnh báo hoặc câu hỏi. Giới hạn 120.000 ký tự phản hồi, 100 mục, 8.000 ký tự mỗi chuỗi.

Mỗi mục gồm title, detail, source và các trường sau. Kiểu mặc định là chuỗi khác rỗng. options là mảng ít nhất hai chuỗi riêng biệt.

| Bước | Trường thêm |
|---|---|
| ORDER | classification (Gốc, Suy luận, Đề xuất), confidence (Cao, Vừa, Thấp), quote trích từ nguồn |
| COMPARE | category (Giữ nguyên, Điều chỉnh, Mới, Không áp dụng, Cần BA xác nhận), basis |
| CONFIG | question, options có Khác, recommendation, basis, impact, state bằng Chờ BA |
| VH | feature, question, reason, options, impact, priority (Cao, Vừa, Thấp) |
| SCREEN | feature, field, display, value, defaultValue, condition, behavior, state, exception |
| STORY | epic, asA, want, benefit, given, when, then, rules, alternative, exception, screen, trace |
| EXPORT | issue, impact, recommendation |
| TEST | result, title, detail đều bằng OK, nguồn S1 |

Kiểm tra lại ngay trước khi lưu. Từ chối trùng title trên cùng source, nguồn ngoài danh sách, tham chiếu thừa hoặc thiếu. Nội dung hiển thị như văn bản. Sai schema không cập nhật Order.
