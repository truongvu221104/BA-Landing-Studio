# Tri thức và form
Registry có id, meta (project, title, game, landing, version, lark, contributor, date, status, notes), hash SHA-256, created, status, extraction, blocks, warnings, diffs và items. Mỗi block có at theo số khối.dòng, heading, layout, text, ids và hash ảnh. Cùng nội dung hoặc cùng mã dự án và phiên bản bị chặn.

Item có id, name, description, category, kind, scope, variants, rules, preconditions, trigger, mainFlow, alternatives, exceptions, rewards, questions, version, created, updated, contributor, reviewer, review, origin, source và sources. Chuỗi rỗng biểu thị chưa có căn cứ. Nguồn chứa document, project, version, hash, at, ids và text. DOCX, AI và BA mô tả nguồn đề xuất. Người duyệt xác nhận riêng.

question, options, type và when tạo tiêu chí. Ví dụ when bằng ["claim","Người chơi bấm nhận"]. Điều kiện tra trường đã hiển thị trước đó, khớp đúng giá trị. Trường phụ thuộc không hoạt động bị loại khỏi sinh Word. Mẫu câu hỏi dùng chung lấy phiên bản của item. Tên nhóm nên khớp tên chức năng trong Order.

New, Duplicate, Enhancement, Variant, Conflict và Unclear là kết quả gợi ý dựa vào nhóm, loại, chữ, số và phủ định. Duplicate cộng nguồn, cập nhật tăng version, biến thể tách ID. BA cần kiểm tra câu hỏi, tiêu chí và nguồn trước duyệt. Phần đối chiếu không đảm bảo tương đương ngữ nghĩa.