# Khảo sát v0.4.0
Python ThreadingHTTPServer phục vụ JS thuần, CSS và font Be Vietnam Pro. backend/engine.py đọc Excel với openpyxl, giữ tọa độ, phân loại theo luật và TF-IDF. frontend/js/app.js quản lý d, tab, localStorage.order và previous, kiểm tra thay đổi ở tab khác. projectId sinh khi phân tích, mẫu cũ có thể thiếu ID. Không có số phiên bản bất biến cho mỗi lần chỉnh sửa.
backend/storage.py và studio.py lưu tệp, ảnh, ZIP. backend/shared.py và knowledge.py quản lý thư viện, đối chiếu và thư mục đồng bộ Drive. backend/app.py kiểm tra Origin POST và xuất Word. ai/prompts.py, engine, vision, knowledge, review_tasks tạo yêu cầu OpenAI cho Order, hình, trích xuất và tư vấn thư viện qua ai_service. Không có cầu nối Project ChatGPT.
 
Chạy run_qa.py trên bản sao tách biệt trước chỉnh sửa. Các nhóm đầu orders, import_browser, schema, smoke, flow, studio, browser đạt. Xem TEST-REPORT cho kết quả đầy đủ.
 
Không tìm thấy connector đã xác minh hỗ trợ phiên Edge theo URL. [Điều khoản](https://openai.com/policies/terms-of-use/) hạn chế trích xuất tự động. Không cài extension đọc DOM. Chỉ kiểm tra cú pháp URL và mở liên kết. BA kiểm tra quyền, đăng nhập, hội thoại, Project, model, chế độ, gửi, đính kèm ảnh, chờ hoàn tất và sao chép thủ công. Chưa có URL thật. Không suy ra model máy chủ hay hạn mức API.
