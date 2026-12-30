# Quy ước giao diện

Kế thừa frontend/css/workspace.css và fonts.css. Be Vietnam Pro cục bộ, dự phòng Segoe UI và Arial.

| Vai trò | Giá trị |
|---|---|
| Thao tác chính | --color-primary #0f766e, hover #115e59 |
| Nội dung | --color-text #1e293b, --color-header #10263f, phụ #526479 |
| Nền | --color-background #f5f7fa, --color-surface #fff |
| Phân cách | --color-border #e2e8f0 |
| Chữ | Tiêu đề 20 px, nhóm 16 px, nội dung 14 px, chú thích 12–13 px |
| Khoảng cách | 4, 8, 12, 16, 24 px. Form 24 px hai bên, panel 16 px. |
| Kích thước | Popup 500 px, tối đa 100vw trừ 24 px. Panel clamp(400px, 31vw, 460px). |
| Điều khiển | Nút tối thiểu 40 px, ô nhập 42 px, bo góc 8 px. |

Mục đang chọn có gạch chân và aria-current. Điều khiển icon có title và aria-label. Focus dùng outline có sẵn. Footer nằm ngoài vùng cuộn. Dùng reduced-motion và không mô phỏng tiến độ.
