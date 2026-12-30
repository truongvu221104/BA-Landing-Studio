# Kế hoạch QA
Dùng Windows, Python 3.12, Node, Playwright và Edge. Chạy trong bản sao tạm, gỡ OPENAI_API_KEY và BA_HOME khỏi môi trường QA. Tránh chạy trực tiếp script legacy trên source có dữ liệu.

    .\.venv\Scripts\python -m pip install -r requirements-qa.txt
    .\.venv\Scripts\python run_qa.py
    .\.venv\Scripts\python run_qa.py shared_library knowledge_cycle knowledge_ui

- Kiểm thử hàm parser, so sánh, câu hỏi phụ thuộc, schema AI, hash, ZIP và migration.
- Tích hợp bốn thư mục với một nguồn. Kiểm tra 14 kịch bản trong TEST_REPORT. Ép lỗi trước chuyển manifest, thử khóa độc quyền và chạy lại.
- Edge thao tác UI. Chu trình XLSX đến Word và nhập lại sử dụng API thực trong tiến trình với AI và chỉnh sửa Lark mô phỏng.
- Nghiệm thu riêng trên 4 máy công ty với quyền SMB, Cloud, Lark, ngân sách AI và dữ liệu đã được phép. So hash ở các máy, thử BA chỉ có quyền gửi, mất mạng giữa ghi và khôi phục. Chỉ dùng tài liệu giả khi kiểm tra quyền.