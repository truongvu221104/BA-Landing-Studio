# BA Landing Studio 0.4.0
Mỗi BA chạy app.py trên loopback. Trình duyệt giao tiếp bằng HTTP, chỉ POST cùng Origin. Không có máy chủ ứng dụng chung hay cơ sở dữ liệu. Lark giữ bản chính thức. Adapter Folder làm việc với filesystem, không có API Lark.

| Thành phần | Trách nhiệm |
|---|---|
| backend/app.py | Định tuyến cũ, /local, /references, /shared, kết xuất Word |
| engine, configuration, reference, validation, quality | Đọc Order, ghép mẫu, điều kiện, kiểm tra và cảnh báo |
| studio, document_generator | Ảnh, vùng, chữ ký, ZIP, câu trả lời đã duyệt và nội dung Word |
| knowledge | Đọc DOCX theo khối, phân loại, so sánh và đưa câu hỏi vào Order mới |
| shared.Service | Registry, queue, kiểm tra và phát hành |
| storage.Folder, backup | Tệp bất biến, snapshot, sao lưu và phục hồi |
| frontend/modules/shared.js | Tám màn hình và thao tác duyệt |
| ai | Order, Vision, extraction qua knowledge, tác vụ đề xuất qua review_tasks |

Order → TF-IDF + khớp nhóm cục bộ → fields → BA duyệt → Word → Lark → DOCX → trích đoạn → đóng góp → duyệt phát hành → cache máy khác. Không gửi yêu cầu AI khi mở thư viện hay đồng bộ.

Ưu tiên quyết định đã chốt, Order, màn hình có chữ ký hợp lệ, mẫu đã duyệt, sau cùng là đề xuất. Phần sinh Word dùng quy tắc cục bộ. Tác vụ bổ sung AI độc lập có giới hạn đầu vào và kiểm tra mã đoạn. Không áp dụng prompt nhập từ tài liệu.