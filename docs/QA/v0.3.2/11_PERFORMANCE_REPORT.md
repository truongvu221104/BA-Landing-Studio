# Hiệu năng đo trên Windows

Đơn vị ms trừ khi có ghi chú. Cũ là 0.3.1, mới là mã ứng viên. Phiên đã có dependency. start.bat đạt 3.964 và 3.746 giây so với 3.545 và 3.643 giây trước đó. Không tính tải dependency lần đầu.

|Tác vụ|P95 cũ|N mới|Đầu|Min|TB|Median|P95 mới|Max|
|---|---|---|---|---|---|---|---|---|
|import|258.21|20|70.52|21.0|28.1|24.44|50.54|70.52|
|tab|51.24|200|18.35|10.75|21.89|16.95|43.49|61.53|
|input|11.36|30|8.81|6.36|7.38|7.04|8.81|15.65|
|form|32.16|30|21.39|17.9|22.6|22.56|25.07|31.25|
|edit|28.02|200|71.06|13.12|17.24|16.73|19.15|71.06|
|save|256.83|30|316.3|128.17|144.37|137.81|154.25|316.3|
|open|42.28|30|26.26|23.28|25.1|24.79|28.07|28.3|
|photo|43.28|30|43.12|26.9|30.13|29.41|33.72|43.12|
|generate|190.81|20|68.24|38.32|47.89|40.75|67.36|68.24|
|docx|1263.89|10|648.81|593.97|629.96|622.64|695.05|695.05|

So với mục tiêu, P95 chuyển tab dưới 150, nhập dưới 100, form dưới 500, lưu dưới 500, mở dưới 1000, ảnh dưới 500. Các lần lặp bao gồm lần đầu. Xem baseline/artifacts/performance/stability.json và final/performance/stability.json. Tải ngắn cũ 36.8 s, CPU tích lũy chênh 47.60 s, RAM đầu / cao nhất đã lấy mẫu / cuối 664.7 / 1025.9 / 1025.9 MiB. Tải ngắn mới 25.6 s, CPU tích lũy chênh 38.10 s, RAM đầu / cao nhất đã lấy mẫu / cuối 706.7 / 1063.5 / 1063.5 MiB. RSS cộng theo cây tiến trình, có thể tính trùng vùng nhớ dùng chung. CPU phụ thuộc các tiến trình con còn sống.

## Backend chạy 30 lượt cùng đầu vào

|Bản|Tác vụ|N|Đầu|Min|TB|Median|P95|Max|TB từ lần 2|CPU s|RSS cuối MiB|
|---|---|---|---|---|---|---|---|---|---|---|---|
|old|rank|30|24.51|14.74|18.0|16.12|24.51|51.41|17.78|0.5|173.0|
|old|T031|30|1103.24|766.5|1194.71|1123.06|1806.11|2322.28|1197.86|30.48|284.6|
|new|rank|30|20.42|0.0|0.68|0.0|0.02|20.42|0.0|0.03|175.1|
|new|T031|30|839.41|558.49|599.36|580.08|686.13|839.41|591.08|17.44|245.4|

rank đo tìm nghiệp vụ ở backend (mục tiêu 200), T031 gồm phân tích và đọc Excel cục bộ (2000). Không bao gồm hiển thị hoặc mạng. Dữ liệu trong performance/old.jsonl và new.jsonl. openpyxl cảnh báo tên sheet dài trên dữ liệu thử.

## Word với ảnh lặp

|US|UI|Word cũ|Word mới|Chênh|Nén mới|Mở mới|RSS MiB|
|---|---|---|---|---|---|---|---|
|30|10|2883.98|3184.71|300.73|15.11|4.34|281.6|
|50|30|5077.59|5200.51|122.92|23.06|6.79|225.7|
|100|50|10639.85|10238.83|-401.02|50.06|11.67|285.7|

Một lần mỗi cỡ tải, mục tiêu lần lượt 5000, 8000, 12000. Ba lần đều trong ngưỡng. Trước lần chỉnh cột cuối, mẫu 100 US mất 10.981,68 ms (before-layout/test-results/performance.json). Thời gian có dao động dù đã xử lý ảnh lặp. Có tác vụ song song, chưa thể kết luận cải thiện ổn định. Xem final/test-results/performance.json và baseline/artifacts/test-results/performance.json.

Các đường dẫn bằng chứng tính từ [artifacts/v0.3.2](../../../artifacts/v0.3.2/).
