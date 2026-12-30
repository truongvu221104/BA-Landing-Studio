# BA Landing Studio 0.4.0 – Shared Knowledge Edition

Bản nội bộ chờ kiểm chứng trên hạ tầng công ty. Chạy local bằng start.bat. Python 3.12, không yêu cầu máy chủ dữ liệu.

1. [Cài đặt](docs/guides/INSTALLATION_GUIDE.md) và [chuyển dữ liệu](docs/upgrade/DATA_MIGRATION_PLAN.md). Nên đặt BA_HOME bên ngoài mã nguồn, tách riêng từng người.
2. [Cấu hình dùng chung cho 4 BA](docs/guides/SHARED_LIBRARY_SETUP.md). Chỉ định một máy phát hành, kiểm tra ACL trước khi dùng tài liệu thật.
3. [Xử lý Order và xuất Word](docs/guides/BA_USER_GUIDE.md) → review trên Lark → [nhập và đóng góp](docs/guides/KNOWLEDGE_CONTRIBUTION_GUIDE.md).
4. [Sao lưu và phục hồi](docs/guides/BACKUP_RESTORE_GUIDE.md) · [Khắc phục lỗi](docs/guides/TROUBLESHOOTING.md) · [Báo cáo triển khai](docs/upgrade/IMPLEMENTATION_REPORT.md) · [Kiểm thử](docs/testing/TEST_REPORT.md).

Chỉ dùng run_qa.py để kiểm thử trong bản sao tạm. Các lệnh legacy dưới đây là tài liệu lịch sử, có thể ghi lại mẫu nếu chạy trực tiếp.

## Hướng dẫn giao diện từ bản RC

Bản thử nghiệm Order & UI/UX Redesign trên Windows. Giải nén vào thư mục mới, chạy `start.bat` với Python 3.12. Khi cài lần đầu cần pip và Internet. Không cần khóa AI cho quy trình thông thường.

1. Chọn Mở Excel, JSON, ZIP. Gói demo có `data/samples/Demo.xlsx`.
2. Chọn thẻ thống kê, xem nguồn hoặc sửa từng trường. Lưu trong hộp thoại để áp dụng. Chọn Nguồn Excel để xem dữ liệu theo nghiệp vụ hoặc lưới gốc.
3. Rà phạm vi trong Chức năng. Sang Đối chiếu để liên kết hoặc chọn phần cần sao chép. Tự kiểm tra tên, ngày, quà và URL từ mẫu khác.
4. Hoàn thành Cấu hình, Xác nhận VH, Giao diện, Rà soát User Story. Kiểm tra trước khi xuất Word. Dùng ZIP khi chuyển máy để giữ ảnh.
5. Chạy `run_qa.bat` trên source nội bộ. Chạy `.venv\Scripts\python.exe run_qa.py workspace` để kiểm riêng màn hình mới. Kết quả ở `artifacts/v0.4.0/`. Các bài cần Order thật sẽ bị chặn trên bản demo.


Bản kiểm thử nội bộ chưa nghiệm thu. Không coi quyết định QA giả lập là căn cứ cho dự án thật.

## Cấu trúc thư mục (sau khi sắp xếp)

- `backend/`: HTTP server, phân tích Order, cấu hình, sinh và kiểm tra tài liệu.
- `ai/`: prompt, kết nối OpenAI và phân tích hình ảnh.
- `frontend/`: giao diện HTML và JavaScript.
- `data/`: thư viện nghiệp vụ, JSON Schema và dự án mẫu.
- `tests/`: kiểm thử; các script thử cũ ở `tests/legacy/`.
- `scripts/`: công cụ seed thư viện và điều phối QA.
- `config/`: mẫu biến môi trường.
- `docs/QA/`: tài liệu QA; `releases/`: các gói phát hành.
- `test-data/`, `artifacts/`, `.venv/` và `.studio/` (nếu đã phát sinh): giữ nguyên dữ liệu đầu vào, kết quả, môi trường và ảnh/cache cục bộ.

Cách mở vẫn là chạy `start.bat` tại thư mục BA. `app.py` và `run_qa.py` ở gốc là điểm gọi tương thích; code thực nằm trong thư mục chức năng. Các URL giao diện/API và cổng mặc định không thay đổi.

Chạy QA an toàn bằng `run_qa.bat` hoặc `.venv\Scripts\python run_qa.py`: runner tự tạo bản sao tạm để các test không ghi đè dữ liệu thật. `BA_REFERENCE` chấp nhận cả cấu trúc mới và cấu trúc cũ. Các lệnh test lẻ cũ có thể ghi dữ liệu mẫu; chỉ chạy trong bản sao, đặt `PYTHONPATH=.` từ thư mục gốc.

## Cài đặt và sử dụng

1. Giải nén vào thư mục mới. Cài Python 3.11 hoặc 3.12 kèm pip trên Windows. Chạy start.bat. Lần đầu cần Internet để cài thư viện. Dùng địa chỉ loopback in trên màn hình, mặc định http://127.0.0.1:8765. Khi cổng bận ứng dụng chuyển cổng, dữ liệu trình duyệt tách theo từng cổng.
2. Mở XLSX hoặc ZIP. Bản ZIP ứng viên chỉ kèm dữ liệu minh họa, bao gồm cả hai nút thử. Tệp data/samples/Demo.xlsx dùng để thử import. Các tài liệu thật và thư viện nội bộ vẫn ở workspace riêng.
3. Mở Đối chiếu. Liên kết mẫu chỉ ghi nguồn. Dùng Chọn và sửa trước để đánh dấu các phần muốn chuyển, bỏ số liệu cũ rồi áp dụng. Không chọn lại mẫu nếu cần giữ nguyên phần đang viết.
4. Chốt từng nhóm trong Cấu hình và Xác nhận VH, ghi nguồn và xử lý các trường Khác. Dùng Giao diện để thêm ảnh, tạo dòng và khoanh vùng. Duyệt lại sau thay đổi. Tại Xuất tài liệu, xử lý BLOCKER và rà từng WARNING trước khi tải Word.
5. Lưu ZIP để mang theo ảnh. Lưu và đóng các tab đang sửa trước khi chuyển phiên bản. Không ghi đè thư mục gốc. Khi cần khôi phục, mở ZIP đã lưu trong bản cũ ở thư mục riêng.

## AI và dữ liệu

Mặc định chạy cục bộ. Chỉ cấp biến môi trường OPENAI_API_KEY ở máy chủ khi đã được phê duyệt dữ liệu và chi phí, sau đó khởi động lại. Không đưa khóa vào source hoặc tệp cấu hình mẫu. Tham khảo config/config.example. Cache phân tích Order nằm trong bộ nhớ tiến trình, Vision lưu trong .studio. Yêu cầu 429, 500, 502, 503, 504 có thể thử lại một lần.

## Kiểm thử

Cài Node 18+ và Edge. Chạy run_qa.bat. Để thử riêng bản demo, chạy run_qa.bat startup business decisions stability images integrity recovery zoom. Bộ đầy đủ cần BA_DATA trỏ tới thư mục Order/DOCM và BA_REFERENCE trỏ tới thư mục nguồn nội bộ chứa data/logic.json và samples. Nếu thiếu dữ liệu, nhóm phụ thuộc được đánh dấu BLOCKED. Bản nội bộ chạy tại workspace đã có sẵn hai nguồn này.

Chạy run_qa.bat soak riêng để thử 60 phút. Lệnh run_qa.bat clipboard thay nội dung clipboard bằng văn bản QA. Chạy tests/render.ps1 bằng PowerShell có Microsoft Word rồi dùng Python chạy tests/check_documents.py. Kết quả cục bộ ở artifacts/v0.4.0. Không chia sẻ bằng chứng chứa dữ liệu dự án.

## Tài liệu tham khảo các bản trước

# BA Landing Studio 0.3.1 • Bản kiểm thử nội bộ

Chạy start.bat trên Windows với Python 3.11 hoặc 3.12 và pip. Nếu đã tạo .venv, có thể chạy trực tiếp .venv\Scripts\python app.py. Trình duyệt mở theo URL được in ra. Khi 8765 bận, ứng dụng thử các cổng tiếp theo. Đặt BA_PORT để chọn cổng cố định. LocalStorage tách theo cổng, nên lưu ZIP trước khi đổi cổng.

Dùng biến môi trường OPENAI_API_KEY của phiên chạy ứng dụng nếu đơn vị đã cho phép. Không lưu khóa vào tệp hay chụp màn hình có khóa. Khởi động lại sau khi cấu hình. Xem phần AI tùy chọn bên dưới. Chạy QA sẽ bỏ khóa khỏi môi trường con.

## Hồi quy Windows

- Cài Node 18+. Chạy run_qa.bat hoặc dùng Python cài requirements-qa.txt rồi chạy python run_qa.py. Dùng Edge có sẵn, hoặc đặt BA_CHROME tới tệp thực thi, hoặc python -m playwright install chromium.
- Đặt BA_DATA đến thư mục riêng có ba XLSX chứa mã T031, T028, T037 và DOCM T037 Server. Mặc định dùng test-data. ZIP phát hành bỏ tài liệu gốc. Không có dữ liệu thì các nhóm liên quan bị chặn. Các lệnh test cũ ở dưới chỉ chạy trong bản sao vì có ghi đè mẫu.
- Ví dụ chạy riêng bằng .venv\Scripts\python run_qa.py images recovery. Tệp kết quả ở artifacts. Không chia sẻ log, trace, ảnh hay Word ra ngoài nhóm được phép.
- Khi có Word trên Windows, chạy tests/render.ps1 bằng PowerShell rồi python tests/check_documents.py. Xem hướng dẫn thử tay tại docs/QA/01_TEST_PLAN.md và kết luận tại docs/QA/11_FINAL_QA_REPORT.md.

## Hướng dẫn gốc 0.3.0 • Giao diện từ ảnh

## Khởi động nhanh trên Windows

1. Giải nén toàn bộ vào thư mục mới có quyền ghi. Dùng Python 3.11 hoặc 3.12 kèm Python Launcher. Chạy start.bat trong BA. Lần đầu cần mạng để cài thư viện. Nếu ứng dụng cũ còn chạy, lưu dự án rồi dừng bằng Ctrl+C trước khi chạy bản mới. Truy cập http://127.0.0.1:8765 và nhấn Ctrl+F5.
2. Mở Excel, JSON cũ hoặc mẫu T031. Xác nhận nghiệp vụ rồi vào bước 5 **Giao diện**. Đề xuất từ US tạo một mục cho mỗi nghiệp vụ chưa liên kết. Chỉnh lại theo Figma. Gộp bằng số thứ tự, tách dòng đang chọn sang bản sao có cùng ảnh, liên kết nhiều US nếu cần.
3. Dán ảnh Ctrl+V, kéo thả hoặc chọn file. Đặt nền tảng và trạng thái cho từng ảnh. Có thể thêm ảnh tổng thể, PC, Mobile hoặc nhiều trạng thái vào cùng section. Ảnh PNG/JPEG/WebP tối đa 16 MB và 24 triệu pixel mỗi ảnh. Để giữ chữ nhỏ rõ, cắt từng section trước khi phân tích. Chế độ Cắt bản sao tạo thêm ảnh khi kéo chuột.
4. Chọn **Phân tích AI** để xem trước các thay đổi. Bỏ chọn dòng không muốn áp dụng. So khớp dòng theo tên chính xác, kiểm tra kỹ các nút trùng tên. Khóa dòng đã chốt để chống ghi đè. Khi không dùng AI, chọn Thêm dòng hoặc lấy mẫu US. Điền tên và mô tả, xử lý các câu hỏi. Mẫu địa phương lưu cấu trúc và nội dung, không mang theo ảnh.
5. Chọn Vùng ở dòng cần gắn, kéo trên ảnh để vẽ hoặc thay kích thước. Chọn Di chuyển để kéo khung. Nhấn vào vùng để xem mô tả. Một dòng có thể có một khung trên mỗi ảnh. Hãy kiểm tra số vùng và nội dung trước khi duyệt.
6. Khi thay ảnh, dùng Xem bản trước và So sánh V1/V2 để đối chiếu với bản ngay trước. Kiểm tra lại các dòng, vẽ lại khung nếu cần. Duyệt từng giao diện. Các mục không áp dụng sẽ bị bỏ qua. Nếu thiếu ảnh, cần ghi rõ lý do. Khi nghiệp vụ liên quan, dữ liệu chung hoặc nội dung giao diện thay đổi, kiểm tra và duyệt lại.
7. Review US rồi Xuất tài liệu. Word nháp có thể còn lỗi. Word chính thức cần vượt qua kiểm tra. Với US đã liên kết, phần UI riêng thay bảng SCR cũ, hãy đưa các mô tả cũ cần giữ vào mục Giao diện trước. Word 5 cột chỉ dùng STT, tên, định dạng, mô tả và tham chiếu. Chọn 8 cột để có đủ thông tin.
8. Lưu ZIP kèm ảnh trước khi chuyển máy hoặc đổi thư mục. Mở lại ZIP bằng nút trên thanh đầu. ZIP chứa project.json (gồm quyết định, khung và kết quả đã áp dụng) và images/ (gồm phiên bản trước). Tối đa 99 MB nén và 240 MB giải nén. JSON riêng chỉ giữ mã ảnh. Kết quả đang chờ áp dụng có thể mất khi chuyển màn hình. Bộ nhớ trình duyệt chỉ dùng cho dữ liệu văn bản. Giữ thư mục .studio vì có ảnh và cache cục bộ. Chỉ mở dự án tin cậy.

## AI tùy chọn

Thiết lập biến môi trường OPENAI_API_KEY trước khi khởi động. Có thể đặt BA_VISION_MODEL cho mô hình hỗ trợ ảnh và JSON. Nếu trống dùng BA_MODEL, sau đó gpt-4.1-mini. Không đưa khóa vào dự án. Khi chọn phân tích, chỉ xác nhận nếu được phép chia sẻ ảnh và nghiệp vụ với OpenAI. Phân tích theo từng giao diện, không gửi toàn bộ dự án trong một yêu cầu. Phân tích lại dòng có khung chỉ dùng vùng tương ứng kèm lề nhỏ. Có thể đặt BA_INPUT_USD và BA_OUTPUT_USD theo USD/triệu token. Dự toán dựa trên giả định thô, chi phí sau gọi dựa trên token và đơn giá nhập, chưa tính giảm giá. Không dùng làm hóa đơn. Cache theo nội dung yêu cầu, prompt và model. Không gọi AI khi xuất Word.

## Kiểm thử

Dừng ứng dụng. Cài Node 18+, Python cùng requirements.txt, jsonschema và playwright. Chạy python tests/legacy/check_flow.py, node tests/legacy/smoke.js, python tests/legacy/test_studio.py. Có thể truyền đường dẫn Word chứa ít nhất hai PNG khác nhau làm đối số của test_studio.py. Để chạy kịch bản trình duyệt, cài playwright install chromium rồi đặt BA_BROWSER=1. BA_CHROME tùy chọn là đường dẫn tệp chạy Chromium. Các bài test dùng phản hồi AI mô phỏng. Xem docs/QA/QA-0.3.md.

## Tài liệu nền từ phiên bản 0.2.1

# BA Landing Studio 0.2.1

Ứng dụng nội bộ chạy cục bộ cho một BA. Gói có dữ liệu dự án và tài liệu mẫu, chỉ chia sẻ trong phạm vi được phép.

## Bắt đầu

Giải nén toàn bộ, cài Python 3.11 hoặc 3.12 cùng Python Launcher trên Windows rồi chạy BA/start.bat. Lần đầu cần mạng để cài thư viện. Có thể chạy từ thư mục BA bằng hai lệnh sau.

    python -m pip install -r requirements.txt
    python app.py

Mở http://127.0.0.1:8765. Dừng bằng Ctrl+C. Nếu đang chạy bản cũ, hãy lưu JSON, dừng bản cũ, khởi động bản mới rồi tải lại trang bằng Ctrl+F5.

## Thử trong 5 phút

1. Chọn **Thử với mẫu T031** trên màn hình đầu hoặc mở data/samples/T031.json. Giao diện mẫu mở thẳng mục Nạp đúng gói. Tìm hai mốc 4.250 và 42.500 OnG. Kiểm tra các lựa chọn Excel và Word, chọn giá trị VH đã chốt hoặc Khác rồi điền số lượt. Giá trị trong bảng thay đổi khi duyệt.
2. Chọn **Nạp tích lũy** để xem ba câu hỏi phụ. Khi đổi sang **Đúng mệnh giá**, các câu phụ được ẩn và không đưa vào tài liệu. Chọn **Khác** để nhập câu trả lời riêng. Trường số và văn bản cho phép nhập trực tiếp. Ghi nguồn vào ô ghi chú và nhấn **VH đã chốt** nếu có xác nhận.
3. Chọn **Chờ VH** khi chưa đủ dữ liệu. Mở **Xác nhận VH** để xem danh sách và bấm Trả lời. Các câu hỏi chung, bảng xác suất, bảng gói và mốc VIP nằm dưới danh sách. Nếu cần, loại từng nghiệp vụ ngoài phạm vi ở mục Cấu hình.
4. Bấm **Xem thay đổi và duyệt**. Kiểm tra nội dung sẽ thay thế rồi bấm **Xác nhận cấu hình và áp dụng**. Tại Review US, chỉnh phần BA soạn riêng và chọn CONFIRMED sau khi rà soát. Khi sửa cấu hình, duyệt lại trước khi xuất chính thức. Có thể lưu mẫu vào thư viện cục bộ.
5. Trong **Xuất tài liệu**, kiểm tra trước khi xuất, lưu JSON để chuyển máy hoặc tiếp tục sau. Word nháp cho phép còn câu hỏi, Word chính thức cần đủ thông tin và duyệt. Nội dung nháp có thể còn khối sinh tự động của lần duyệt trước. Ưu tiên kiểm tra trùng lặp giữa mẫu cũ và nội dung mới, giới hạn, tham chiếu US/SCR và đặc tả giao diện.

## Dùng Order mới

Mở XLSX hoặc JSON phiên bản 1.0. Bản cũ được bổ sung cấu hình và cần duyệt lại. Xem các dòng Excel tại Order. Đối chiếu cho phép chọn mẫu tham khảo. Áp dụng mẫu sẽ thay phần AC/BR thủ công sau khi hỏi, giữ khối sinh từ cấu hình riêng. Mẫu tự lưu có thể bổ sung lựa chọn cùng loại nghiệp vụ. Mẫu T037 Server mới khác phạm vi VIP. Trình duyệt lưu bản hiện tại, bản trước và mẫu tự tạo. Luôn lưu JSON trước khi đổi máy, xóa dữ liệu hoặc đổi dự án. Chỉ mở tệp tin cậy.

## AI tùy chọn

Đặt OPENAI_API_KEY và tùy chọn BA_MODEL trước khi chạy. Bấm Phân tích thêm với AI trong Order nếu được phép gửi văn bản Excel tới OpenAI. Có thể phát sinh phí. Năm nhiệm vụ trong ai/prompts.py được gộp vào một yêu cầu. Đề xuất AI có thể thiếu hoặc trùng. Các chức năng đã xác nhận hoặc loại khỏi phạm vi được bỏ qua khi ghép đề xuất. Việc sinh tài liệu sau khi BA duyệt dùng quy tắc cục bộ, không gọi API.

## Giới hạn và kiểm thử

Bộ dò cục bộ dùng từ khóa và cấu trúc mẫu. So sánh hai gói với US_007 dựa trên tham chiếu T031 có sẵn theo mã tên tệp. Hình ảnh chỉ ghi nhận vị trí, chưa OCR hay đồng bộ Google Docs. Các điều kiện văn bản tự do cần BA kiểm tra ngữ nghĩa. Chỉ sinh mô tả UI khi có quy tắc phù hợp. Bổ sung hình và các màn hình khác trong tài liệu. Máy chủ chỉ dành cho localhost.

Dùng Python có jsonschema, playwright và Node 18+. Chạy các lệnh sau trong BA. Lệnh test.py ghi lại mẫu từ ba Excel nguồn có tiền tố 01-Phi, 05-T028, 03-T037 với hậu tố 3-3. verify.py tái tạo schema và mẫu Review 8 US. check_flow.py dùng cổng 8765, cần đóng app trước. Để kiểm thử thêm trình duyệt cài playwright install chromium và thêm --browser vào lệnh đầu tiên.

    python tests/legacy/test.py THU_MUC_EXCEL
    python tests/legacy/verify.py
    node tests/legacy/smoke.js
    python tests/legacy/check_flow.py

## Bổ sung 0.2.1

Tại màn hình đầu chọn **T037 · Server mới**. Khi đã mở dự án khác, có thể lưu JSON hiện tại rồi mở data/samples/T037-Server.json. Mẫu này được dựng từ Word, khác với data/samples/T037.json là Order VIP. Không cần gọi AI cho mẫu Word. Bản mẫu gồm 7 US, 59 AC, 48 BR và 54 dòng đặc tả UI. Các giá trị gợi ý phải được BA duyệt. Xem US_006 và US_007 để so sánh cách nhận bù. Kiểm tra câu hỏi về tiêu đề liên tiếp ở bước Xác nhận VH, sửa nội dung liên quan trong Cấu hình và Review US trước khi duyệt.

Thư viện đã bổ sung đặc tả giao diện từ cả hai tài liệu T031 và T037 Server. Khi áp dụng mẫu, BA có thể nhập mô tả UI nếu phần nhập tay đang trống. Mẫu có thể chứa số liệu riêng của sự kiện cũ. Kiểm tra các tham chiếu, tránh trùng lặp nội dung tạo từ câu trả lời và mẫu. Khi chuyển dự án cũ sang phiên bản này, các lựa chọn đã điền được giữ lại. Một số mục điểm danh và nạp theo ngày cần duyệt lại nếu có thêm câu hỏi.
