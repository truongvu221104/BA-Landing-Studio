# Tái sử dụng nghiệp vụ

Khi gán cả nội dung mẫu, các giá trị đặc thù đi theo liên kết. Đã tách bước liên kết nguồn khỏi bước chọn và sửa phần muốn chuyển. Đặt dấu nhận biết trên dữ liệu nguồn, kiểm đích sau liên kết, sau áp dụng phần đã chỉnh và kiểm bảo vệ VH.

```
PASS T028 T037
PASS T037 T028
PASS T031 Birthday
PASS Birthday T031
PASS Server NewServer
PASS Birthday Custom
PASS protected VH
```

6/6 cặp chạy qua JavaScript trong Node VM với một chức năng đại diện mỗi nguồn. Xem logs/before-reuse.log và final/logs/reuse.log. Chưa phủ mọi biến thể đa chức năng trên giao diện. Khi áp dụng thực tế, rà mốc VIP, thời gian và gói nạp từng dự án.

Các đường dẫn bằng chứng tính từ [artifacts/v0.3.2](../../../artifacts/v0.3.2/).
