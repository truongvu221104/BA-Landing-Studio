# Kiểm kê mã nguồn

Đã kiểm tra tại D:\BA-Landing-Studio-v0.3.0\BA. Trước khi sửa, Git không báo thay đổi. Bản sao lưu .backup/before-v0.4.0-20261230-104652.zip lấy từ HEAD gồm mã nguồn, bài kiểm thử, schema, logic và cấu hình mẫu. Bản sao không dùng để khôi phục dữ liệu cá nhân, ảnh .studio, file Order hoặc thư viện môi trường Python.

## Luồng dữ liệu

- app.py gọi backend/app.py. HTTP trên loopback phục vụ trang, đọc file qua /parse, kiểm tra JSON qua /prepare và khôi phục ZIP qua /unpack.
- backend/engine.py dùng openpyxl đọc ô có dữ liệu, nhận biết ngày, tỷ lệ, nguồn S<n>!A1:B1 và ghép yêu cầu với logic.json bằng TF-IDF. Tên tệp do trình duyệt chuyển qua header File. Không tự phục hồi dấu trên tên đã bị thay đổi.
- backend/configuration.py chuẩn hóa UID và trường có điều kiện. dynamic-form.js xử lý lựa chọn, duyệt, thay đổi và xác nhận VH. studio.js và backend/studio.py quản lý ảnh theo nội dung, các phiên bản, vùng chọn và tệp di động.
- backend/app.py, quality.py, validation.py và document_generator.py tham gia kiểm tra và xuất Word. Không sửa điều kiện xuất chính thức.
- index.html trước đây chứa CSS, mã lưu, gọi API và render. Bốn chương trình kiểm thử Node phụ thuộc vào script nội tuyến. Runner sao chép cây frontend vào thư mục tạm. Quy tắc đóng gói cũ bỏ qua CSS và WOFF2.

## Rủi ro

Tệp JSON không mang theo dữ liệu nhị phân. Bản trước không lưu nội dung ảnh Excel. Diễn giải số 0/1 cần ngữ cảnh. Tên tệp hoặc nhãn hiển thị không đủ để nhận diện chức năng. Chỉ dùng ZIP kiểm thử trong môi trường cô lập. Không chia sẻ ảnh, trace và Word QA chứa dữ liệu thật.
