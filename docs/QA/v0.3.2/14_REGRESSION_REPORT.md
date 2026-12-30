# Hồi quy sau sửa

|Nhóm|Kết quả|Giây|
|---|---|---|
|orders|PASS|7.305|
|import_browser|PASS|10.489|
|schema|PASS|2.967|
|smoke|PASS|0.085|
|flow|PASS|3.338|
|studio|PASS|3.599|
|browser|PASS|6.365|
|stability|PASS|29.315|
|catalog|PASS|1.978|
|approved_text|PASS|2.875|
|business|PASS|2.512|
|decisions|PASS|1.815|
|output|PASS|4.571|
|reuse|PASS|2.354|
|ai_pipeline|PASS|2.64|
|mock_ai|PASS|3.026|
|performance|PASS|24.121|
|scope|PASS|2.893|
|startup|PASS|9.832|
|images|PASS|11.754|
|integrity|PASS|5.227|
|journeys|PASS|233.668|
|recovery|PASS|5.591|
|zoom|PASS|7.658|

Nguồn final/test-results/suite.json và final/logs. Bộ cũ có 15 lỗi đã ghi nhận. Nhóm đối chiếu theo mã lỗi cũ gồm B01 startup, B02–06 và B11–12 business, B07–09 recovery, B10 mock_ai, B13 documents, B14 browser, B15 import_browser. Mã trong 04_BUG_REPORT thuộc đợt 0.3.2 riêng.

03_TEST_CASES tách từng tình huống xung đột, cặp tái sử dụng và hành trình, gộp một số kiểm tra kỹ thuật thành nhóm. Không cộng lại số nhóm chạy hoặc số lần lặp vào tổng ca.

Các đường dẫn bằng chứng tính từ [artifacts/v0.3.2](../../../artifacts/v0.3.2/).
