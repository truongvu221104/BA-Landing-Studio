# Đo hiệu năng tại máy Windows
Mỗi mốc là một phép đo, không phải SLA hoặc phân vị. Có các lần chạy khác cùng máy. Đơn vị ms trừ khi ghi khác.

| US | UI | Đóng ZIP | Mở ZIP | Word nháp | ZIP byte | Word byte | RSS MiB sau đo |
|---:|---:|---:|---:|---:|---:|---:|---:|
|30|10|13,14|4,24|2986,27|36470|95763|271,0|
|50|30|20,97|6,22|5094,80|59079|120839|220,6|
|100|50|42,54|10,94|10439,83|113151|205743|280,8|

Mỗi UI có hai ảnh 800×400 dùng lại và một ảnh lịch sử. RSS là bộ nhớ tiến trình Python, không phải cực đại hay tổng Edge. Không ngoại suy kích thước ZIP cho ảnh thiết kế khác nhau. Xuất Word là bước lâu nhất. Chưa có dữ liệu soak test.

| Order | parse | analyze gồm parse | Import tới nav trên Edge |
|---|---:|---:|---:|
| T031 | 634,29 | 893,35 | 1452 |
| T028 | 119,14 | 319,12 | 923 |
| T037 | 170,06 | 334,31 | 886 |

TF-IDF 13,82 ms, chuẩn hóa PNG 5,73–6,07 ms. Edge chuyển Order sang Đối chiếu 70–109 ms, tải và hiển thị ảnh 49–127 ms. Mở ZIP Change đến nav 128 ms. start.bat chạy với thư viện có sẵn và PIP_NO_INDEX trong 3,752 và 3,743 giây. Khởi động Python khi cổng bận 1,798 giây. Không đo AI thật. Dữ liệu trong logs/performance.log, startup.log, journeys.log và test-results/performance.json.
