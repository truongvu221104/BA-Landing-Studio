# Cài đặt
Windows, Python 3.12, PowerShell. Mở tại thư mục chứa app.py. Lần đầu cần Internet để cài dependencies nếu chưa có.

    $env:BA_HOME = Join-Path $env:LOCALAPPDATA 'BA-Landing-Studio'
    $env:BA_PORT = '8765'
    .\start.bat

Giữ cùng BA_HOME trong những lần chạy sau. Nếu đang dùng bản cũ, xuất ZIP có ảnh và xem [kế hoạch chuyển dữ liệu](../upgrade/DATA_MIGRATION_PLAN.md) trước. Mặc định không đặt biến sẽ dùng .studio. config/config.example là tham khảo, không tự nạp.

Mở đúng địa chỉ 127.0.0.1 in trong cửa sổ. Cổng bận làm ứng dụng chọn cổng khác và LocalStorage khác. Chỉ cấp OPENAI_API_KEY cho tiến trình được phép gọi dịch vụ. Đặt BA_MODEL, BA_VISION_MODEL nếu cần. Không cần AI để nhập, duyệt thủ công, xuất và đồng bộ.