# Mẫu prompt 1.0

Nguồn chuẩn nằm trong frontend/modules/ai-core.js. Mỗi mẫu khai báo ID, tên, version, context, instruction, trường bắt buộc, enum và mảng. Input có file và sources đánh mã S1… Sn. S1 là metadata, vấn đề và quyết định. Các nguồn tiếp theo mô tả chức năng. Dữ liệu JSON ở cuối prompt được coi là bằng chứng không tin cậy.

| ID | Nguồn bổ sung và mục tiêu |
|---|---|
|ORDER|Dòng Excel kèm sheet, số dòng, tọa độ ô. Phân biệt gốc, suy luận và đề xuất|
|COMPARE|Tối đa ba mẫu khớp mỗi chức năng, mỗi đoạn luật tối đa 600 ký tự. Đánh giá tái sử dụng|
|CONFIG|Thông tin trường và lựa chọn, hỏi BA và có Khác|
|VH|Tổng hợp câu hỏi, ưu tiên và tác động cho vận hành|
|SCREEN|Mô tả màn hình, trạng thái, hành vi, ảnh BA tự đính kèm|
|STORY|Mục tiêu, luật, AC, dữ liệu đã sinh và màn hình. Rà soát truy vết|
|EXPORT|Kiểm tra chéo yêu cầu, xác nhận và đặc tả trước xuất Word|
|TEST|Chỉ chuỗi OK, không đọc Order|

Nếu vượt 180.000 ký tự, thu gọn bản sao Order. Không tự cắt dữ liệu đã chốt.
