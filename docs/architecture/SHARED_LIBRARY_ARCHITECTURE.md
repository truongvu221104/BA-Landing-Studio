# Kho chung
Một thư mục riêng chứa manifest.json, objects/<sha256>.json, versions/<sha256>.json, contributions/<id>.json, reviews/<id>.json và publish.lock tạm thời. Chỉ người phát hành được ghi ngoài contributions. Cloud cần một máy phát hành duy nhất. Khóa thư mục không phối hợp các bản sao Cloud. Tên BA chỉ để ghi nhận.

Mỗi object chứa lô thay đổi đã duyệt và nguồn, có thể chứa DOCX Base64 khi BA chọn. Biến thể giữ ID riêng. Lịch sử là danh sách lô của manifest và các manifest cũ. Mục hiện hành là phiên bản cuối theo ID. Không dùng dữ liệu bị loại khỏi manifest mới. Lịch sử cục bộ chỉ gồm những phiên bản máy đã nhận.

Adapter Folder cung cấp manifest, blob, install, records, snapshot, commit và lock. Provider Lark tương lai cần thêm adapter cho inbox, reviews và cơ chế kiểm soát phiên bản tương đương. Hiện dùng đường dẫn filesystem cho inbox và ACL. Không dùng tên người đóng góp để xác thực.