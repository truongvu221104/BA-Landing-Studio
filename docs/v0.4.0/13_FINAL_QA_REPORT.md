# Báo cáo nghiệm thu kỹ thuật 0.4.0-rc1

**Trạng thái phát hành thử nội bộ.** Chưa xác nhận hoàn thành toàn bộ tiêu chí để gắn nhãn chính thức.

## Kết quả có bằng chứng

- Hồi quy từ một lượt chạy toàn bộ, 25/25 nhóm đạt, 0 lỗi, 0 bị chặn. Tệp chuẩn là artifacts/v0.4.0/final/test-results/suite.json. Không dùng tệp suite.json của lượt trung gian ở thư mục cha để kết luận. Hành trình đạt 30/30. Chi tiết theo nhóm tại 11_REGRESSION_REPORT.md.
- Môi trường Python 3.12, Edge và Node. Các bài HTTP AI, retry, timeout, lỗi 401/429/500, cache, token, bảo vệ dữ liệu đã chốt và Vision dùng mock. Không kiểm thử API thật theo phạm vi được giao. Hủy phân tích không phát sinh request trong bài bổ sung logs/extra.log.
- Microsoft Word đã xuất 15 tài liệu từ bộ 1366 và ba bản nháp đầu vào, tổng 323 trang. Trình kiểm tra không phát hiện trang trắng hay chữ nằm ngoài khổ trang. Xem word-check/test-results/documents.json. Đây là kiểm tra tự động trên mẫu, không phải duyệt thủ công mọi trang.
- T031, T028 và T037 có lần lượt 74, 6 và 20 vị trí ảnh được đọc. Toàn bộ mã băm tệp ảnh Excel có trong ZIP trùng với dữ liệu tham chiếu. Xem test-results/embedded.json. Ca logs/roundtrip.log còn kiểm tra sửa tên, bổ sung chức năng ngoài phạm vi, khôi phục tại kho trống và đối chiếu dữ liệu dự án rồi xuất Word.
- Kiểm tra riêng trên Edge cho thấy ứng dụng xử lý workbook 5.001 hàng, hiển thị tối đa 60 hàng mỗi trang. Bằng chứng ở performance/ui.json. Ảnh trước và sau thực tế ở screenshots/before và screenshots/after. Ảnh chụp từ lượt hồi quy cuối ở final/screenshots.
- Demo được giải nén vào thư mục tạm, cài môi trường mới bằng start.bat, mở Demo.xlsx, liên kết, xuất Word nháp, lưu ZIP và mở lại. Không dùng khóa AI. Xem logs/package-final.log. Đã so khớp tệp backend, ai và frontend trong gói với workspace, kiểm tra đúng MIME của 26 tài nguyên và 6 phản hồi 404 có chủ đích ở test-results/assets.json.
- ZIP phát hành thử releases/BA-Landing-Studio-v0.4.0-rc1.zip. SHA-256 75fc3ddfcd3d97819d3e2ad9ea25b9bb80a93d578a891d23c946383ae9a1b97d. Dữ liệu mẫu minh họa được tạo riêng. Không gửi thư mục artifacts cho bên ngoài.

## Phần còn mở

1. Cần BA xác minh cách nhóm nội dung và checkbox với các bố cục Excel khác. Bộ phân tích hiện dựa vào quy tắc và tiêu đề. Chưa kiểm chứng toàn bộ mẫu tùy biến, công thức, dữ liệu thiếu và mọi xung đột giữa AC và BR trong phần thống kê. Kiểm tra xuất bản hiện có vẫn là bước bắt buộc để rà lỗi.
2. Phạm vi xác nhận nguồn còn giới hạn. Khi có nhiều tham chiếu, nút Nguồn nhảy đến vùng đầu. Bản cũ không có lịch sử gốc không thể khôi phục lịch sử từ JSON. Hoàn tác áp dụng một thao tác sửa thông tin Landing. Không có lịch sử hoàn tác chung cho mọi màn hình.
3. Tìm toàn workbook giới hạn 50 liên kết hiển thị. Phân trang áp dụng cho lưới Excel, không áp dụng cho mọi bảng tổng hợp. Ảnh tải theo yêu cầu có thể làm thay đổi chiều cao vùng xem. Bộ lọc danh sách chia sẻ giữa hai bước. Trạng thái hoàn thành điều hướng chỉ phản ánh một phần dữ liệu, không thay cho duyệt.
4. Chưa thực hiện thử tải liên tục 60 phút và kiểm tra clipboard thật của hệ điều hành. Các ca dán ảnh tự động dùng sự kiện giả lập. Chưa kết luận bộ nhớ ổn định dài hạn. Bài zoom riêng tập trung vào Giao diện, chưa bao phủ mọi tổ hợp màn hình, độ rộng và zoom. Chưa có nghiệm thu nghiệp vụ thực tế với Vận hành.
5. Chưa có bộ kiểm tra đầy đủ cho mức độ truy cập bàn phím, mọi trạng thái lưu, thao tác thêm trùng nội dung và từng tổ hợp lọc. Không có căn cứ để khẳng định không còn lỗi P0/P1 ngoài phạm vi đã chạy.

Không có thao tác commit, push hoặc deploy. Git không ghi nhận thay đổi trong data hoặc test-data. Bản sao nguồn trước chỉnh sửa được mô tả tại 00_SOURCE_AUDIT.md.

