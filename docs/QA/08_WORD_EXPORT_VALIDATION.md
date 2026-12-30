# Kiểm tra đầu ra Word

Đã mở lại 15 tệp DOCX bằng python-docx. Microsoft Word render 15 PDF gồm 319 trang. Một lần render gặp khóa tệp, đã chạy lại các tệp chưa cập nhật. Xem render.log và render-retry.log. tests/check_documents.py kiểm tra tiêu đề, nhãn bản xuất, người duyệt, ảnh nội tuyến, nội dung bảng, các trang nghi trống và khối vượt trang. Không có cảnh báo theo phép kiểm tra này.

| Hành trình | Số trang mỗi bản nháp và chính thức | Số bảng | Ảnh |
|---|---:|---:|---:|
| T031 | 34 | 96 | 1 |
| T028 | 16 | 50 | 1 |
| T037 VIP | 18 | 55 | 1 |
| Server mới | 22 | 39 | 1 |
| Sinh nhật | 19 | 54 | 1 |
| Thay đổi | 17 | 49 | 1 |

Ba bản nháp từ test.py không chứa ảnh, lần lượt T031 38 trang, T028 14 trang và T037 15 trang. T028 ở luồng Edge chọn 5 cột, phần còn lại chọn 8 cột. Phần kiểm tra ảnh số lượng lớn dùng dữ liệu tổng hợp, không render bằng Word.

Mở artifacts/screenshots/*-pages.png để xem bố cục từng tài liệu. Bản T031 giảm từ 43 xuống 34 trang sau khi đổi độ rộng cột và khoảng cách. Một số trang còn ít dòng do tách US. Kiểm tra tọa độ và ảnh thu nhỏ không loại trừ chữ bị chồng hoặc cách xuống dòng chưa hợp lý. Chưa soát thủ công đủ 319 trang. Các bản có nhãn ĐÃ DUYỆT đều dùng VH giả lập.
