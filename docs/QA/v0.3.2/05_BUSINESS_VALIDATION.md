# Xung đột và quyết định VH

T031 có hai nguồn khác nhau. Chọn Excel giữ 10/100 lượt, chọn tham chiếu giữ 3/10, chọn Khác dùng giá trị BA nhập (đã thử 17). Khi chưa quyết định, giữ trạng thái chờ. Đổi tên tệp không đủ căn cứ gán logic. C26 và C27 kiểm phạm vi, nguồn, bảng quà và nội dung đã sửa sau sinh.

BLOCKER yêu cầu giải quyết trước xuất cuối. WARNING cần BA đọc lại vì câu tự do có thể mang nhiều nghĩa. Kết quả sau kiểm khả năng phát hiện, không xác nhận quy tắc thực tế của sự kiện.

|Ca|Nhóm|Mức yêu cầu|Thông báo đối chiếu|Kết quả|
|---|---|---|---|---|
|C01|Điểm danh|BLOCKER|trước ngày|PASS|
|C02|Điểm danh|BLOCKER|vượt thời gian|PASS|
|C03|Điểm danh|BLOCKER|vượt thời hạn|PASS|
|C04|Điểm danh|BLOCKER|bỏ lỡ|PASS|
|C05|Điểm danh|WARNING|mỗi ngày|PASS|
|C06|Điểm danh|WARNING|tự động|PASS|
|C07|Điểm danh|WARNING|thiếu phần thưởng|PASS|
|C08|Điểm danh|WARNING|số lượng|PASS|
|C09|Mốc VIP|BLOCKER|Trùng mốc VIP|PASS|
|C10|Mốc VIP|BLOCKER|mốc VIP không hợp lệ|PASS|
|C11|Mốc VIP|BLOCKER|tăng dần|PASS|
|C12|Nạp đúng gói|BLOCKER|trùng mệnh giá|PASS|
|C13|Nạp đúng gói|WARNING|mệnh giá tham chiếu|PASS|
|C14|Quay thưởng|BLOCKER|nguyên dương|PASS|
|C15|Quay thưởng|BLOCKER|nguyên dương|PASS|
|C16|Quay thưởng|BLOCKER|tỷ lệ|PASS|
|C17|Quay thưởng|BLOCKER|tỷ lệ|PASS|
|C18|Quay thưởng|WARNING|nguồn lượt|PASS|
|C19|Nạp đúng gói|WARNING|nhiều lần|PASS|
|C20|Đăng ký nhân vật|WARNING|nguồn máy chủ|PASS|
|C21|Đăng ký nhân vật|WARNING|nhân vật|PASS|
|C22|Điểm danh|BLOCKER|duyệt lại|PASS|
|C23|Điểm danh|BLOCKER|chưa chốt|PASS|
|C24|Điểm danh|BLOCKER|SCR_999|PASS|
|C25|Điểm danh|WARNING|AC và BR|PASS|

Chi tiết đầu vào và thông báo thực trong final/test-results/decisions.json. VH cần ký xác nhận nguồn lượt, thời gian, điều kiện nhận, giới hạn quà, ngoại lệ và thay đổi sau duyệt.

Các đường dẫn bằng chứng tính từ [artifacts/v0.3.2](../../../artifacts/v0.3.2/).
