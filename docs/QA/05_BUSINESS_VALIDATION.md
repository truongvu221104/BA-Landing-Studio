# Đối chiếu nghiệp vụ
Đơn vị kiểm tra là các điểm đối chiếu dưới đây. Chưa có tập nhãn chuẩn đầy đủ để tính precision hoặc recall theo chức năng. Tệp chính thức tạo khi test có quyết định giả lập, không đại diện cho Vận hành.

| Order | Kỳ vọng đọc độc lập | Kết quả từ hệ thống |
|---|---|---|
| T031 | Sheet 1 dòng 4 tên Ta Là Hắc Ngộ Không, dòng 13 cả hai cờ nền tảng bằng 0. Sheet 5 dòng 21–23 có 425, 4.250, 42.500 OnG tương ứng 1, 10, 100 lượt. Dòng 27–46 có 20 quà | 10 sheet, 18 đề xuất, 10 câu hỏi. Không tự chọn nền tảng. Hai xung đột được gắn với field của gói. Điểm danh và đăng nhập ngày do mẫu Word gợi ý, không đủ căn cứ để coi là Excel xác nhận |
| T028 VIP | Đế Vương Vinh Quy, A28:E32 có 5 mốc, từ Khai Mở đến Chí Tôn. Dòng 35 tách quà nạp đầu. Popup lịch sử code | 4 sheet, 9 đề xuất, 6 câu hỏi. Có 5 mốc, nạp đầu và lịch sử code. Quà nạp đầu không thuộc bảng VIP, cần rà lại ở US |
| T037 VIP | HÀO QUANG TAM QUỐC, dòng 29–34 có 6 mốc. Mốc 6 trên 5 triệu OnG. Dòng 36 đề cập code riêng | 4 sheet, 10 đề xuất, 6 câu hỏi. Đúng 6 mốc. Có cả lịch sử quà và code. Cần làm rõ phạm vi ingame so với giftcode |
| T037 Server | DOCM có 7 bảng User Story, từ xem Landing đến điểm danh. Quy định nạp cách ngày cần đối chiếu tiêu đề liên tiếp | Mẫu riêng có 7 US, 59 AC, 48 BR, 54 dòng UI. Kiểm thử phân biệt hạn nhận trong ngày với nhận bù 14 ngày. Chưa đối chiếu từng dòng DOCM |
| Sinh nhật | Chín tính năng từ đăng nhập đến lịch sử nhận quà, một dòng đổi điểm lặp, ngày kết thúc trước bắt đầu | Đủ 9 khóa mong đợi và thêm Xem Landing. Không nhân đôi đổi điểm. Hành trình đổi ngày kết thúc, dùng giả lập 7 ngày rồi đổi 14 ở Change |

US_007 trong engine dùng hằng số 3 và 10 lượt theo tham chiếu T031. Tệp T031-Review.docm là bản review, không có bản gốc Mùa Đông độc lập để chứng thực. Workflow tự động thử lựa chọn Word. Hành trình T031 dùng lựa chọn đầu theo Excel. Không thay đổi dữ liệu nguồn.

Các kiểm tra chắc chắn gồm tổng và biên xác suất, số nguyên dương, ngày đảo, số ngày vượt khoảng, mốc VIP trùng mã, reset đầu ngày với tích lũy toàn kỳ, liên kết ngoài phạm vi và chỉ số tham chiếu. Quà thiếu lượng, mốc chồng lấn, giới hạn tự do, giao dịch lặp, nhận nhiều lần, hết hạn, thiếu nhân vật và hành vi sau sự kiện cần BA xác nhận. Chưa có bộ phát hiện đầy đủ cho các trường hợp này. TF-IDF không chứng minh hai nghiệp vụ tương đương.
