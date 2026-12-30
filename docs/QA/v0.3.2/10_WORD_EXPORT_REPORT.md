# Xuất Word và so sánh nguồn

Microsoft Word trên Windows đã render 63 DOCX sang PDF. Đã tạo 1347 ảnh trang, trong đó 327 ảnh khác nhau theo SHA-256. Kiểm tra tự động không phát hiện trang trống theo tiêu chí của check_documents.py hay khối vượt biên trang. Xem final/test-results/documents.json, unique-pages.json, final/screenshots/pages và các bảng ảnh review-*.png.

Đợt trước điều chỉnh cột có 1.320 lần ngắt nhãn STT, conditions hoặc exception trong 60 PDF. Xem before-layout/test-results/layout.json và final/test-results/layout.json để so sánh. Kiểm tra hình thu nhỏ giúp nhận biết trang ít nội dung, mật độ bảng, tiêu đề và hình. Một số trang chỉ chứa phần cuối bảng do giữ dòng liền nhau và tách từng US. Đọc mẫu ở kích thước đầy đủ, chưa soát từng chữ và ngắt dòng tất cả trang.

## Đối chiếu ZIP và Word chính thức tại 1366 px

|Dự án|US|AC|BR|Câu hỏi đã nối nguồn|AC trùng trong US|
|---|---|---|---|---|---|
|Birthday|10|54|64|54|0|
|Change|9|49|58|49|0|
|Server|7|100|96|41|0|
|T028|9|37|46|37|0|
|T031|18|92|110|92|0|
|T037|10|41|51|41|0|

Cả 30 bản cuối có 315 US, 1.865 AC, 2.125 BR và 1.570 lượt nối câu hỏi. Tổng gồm các lần chạy lại ở độ phân giải khác nhau. So trường US, quyết định, cấu trúc Given/When/Then, lượt theo gói và số ảnh bằng tests/trace_documents.py. Kiểm riêng Change 7 sang 14 ngày và chiều ngược lại cho dự án Sinh nhật. Xem final/logs/traceability.log. Ba tài liệu T028, T031 và T037 riêng là mẫu kiểm tra thêm.

## Giới hạn so với tài liệu BA

T031-Review.docm có 8 US, 80 AC, 32 BR. Đây là bản review có sẵn, chưa đủ căn cứ coi là bản gốc Mùa Đông. Server mới có 7 US, 59 AC, 48 BR. Xem test-results/reference.json. Server giữ 7 US và bổ sung tiêu chí, quy tắc từ cấu hình. T031 tách nhiều nhóm hơn bản review. Chênh số lượng không chứng minh độ đúng. Câu tự sinh có thể lặp cách diễn đạt hoặc chỉ mô tả điều kiện thay vì hành vi ngoại lệ. BA cần rà ý nghĩa, độ chi tiết, tiêu chí lỗi, tham chiếu và toàn bộ đặc tả màn hình thật. Ảnh và dòng QA chỉ minh họa bố cục.

Các đường dẫn bằng chứng tính từ [artifacts/v0.3.2](../../../artifacts/v0.3.2/).
