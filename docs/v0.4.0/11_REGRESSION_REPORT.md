# Hồi quy 0.4.0-rc1

Nguồn duy nhất cho cột kết quả là artifacts/v0.4.0/final/test-results/suite.json. Mỗi dòng là một nhóm chạy bằng runner cô lập. Số giây gồm cả thời gian khởi tạo tiến trình.

| Nhóm | Baseline | Kết quả | Giây |
|---|---|---|---:|
| orders | PASS | PASS | 12.588 |
| import_browser | PASS | PASS | 19.279 |
| schema | PASS | PASS | 5.507 |
| smoke | PASS | PASS | 0.149 |
| flow | PASS | PASS | 5.576 |
| studio | PASS | PASS | 8.546 |
| browser | PASS | PASS | 17.658 |
| stability | PASS | PASS | 52.751 |
| catalog | PASS | PASS | 2.847 |
| approved_text | PASS | PASS | 4.08 |
| business | PASS | PASS | 3.454 |
| decisions | PASS | PASS | 2.438 |
| output | PASS | PASS | 5.208 |
| reuse | PASS | PASS | 2.873 |
| ai_pipeline | PASS | PASS | 3.189 |
| mock_ai | PASS | PASS | 3.044 |
| performance | PASS | PASS | 30.3 |
| scope | PASS | PASS | 4.366 |
| startup | PASS | PASS | 12.873 |
| images | PASS | PASS | 13.078 |
| integrity | PASS | PASS | 5.898 |
| journeys | PASS | PASS | 323.954 |
| recovery | PASS | PASS | 6.034 |
| workspace | Mới | PASS | 10.283 |
| zoom | PASS | PASS | 8.434 |

Đạt 25/25 nhóm, lỗi 0, bị chặn 0. Bài journeys đạt 30/30 hành trình. Mỗi hành trình là một tổ hợp chiều rộng và dự án, không phải một nhóm riêng.

Chạy thực với Python, Node, Edge và file cục bộ. Các phản hồi AI và Vision dùng mock. Nhóm ai_pipeline và mock_ai kiểm tra chuyên biệt. Một số nhóm khác cũng dùng mock cho phần AI. Dữ liệu quyết định trong hành trình được nhập giả lập để kiểm thử.

Log chi tiết nằm trong final/logs/<nhóm>.log. Lượt trung gian tại thư mục gốc artifacts/v0.4.0 có hai lỗi đổi kho ảnh. Thư mục fix là kiểm tra mục tiêu sau sửa. Không cộng kết quả từ các lượt đó.
