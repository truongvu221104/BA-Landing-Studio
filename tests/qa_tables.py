from pathlib import Path
import json
a=Path('artifacts')
suite=json.loads((a/'test-results/suite.json').read_bytes())
clean=json.loads((a/'test-results/clean.json').read_bytes())
cases=[]
def add(phase,key,source,step,expected,status=None):
 if status is None:status=suite[key][0]
 evidence='logs/'+key+'.log' if key in suite else key
 cases.append([f'TC{len(cases)+1:02}',phase,source,step,expected,status,evidence])
add('03','orders','engine.py','Import ba XLSX, thử xuất khi chưa duyệt','18/10, 9/6, 10/6 theo thứ tự T031, T028, T037. Chặn bản chính thức')
add('02','import_browser','test.py','Edge nhập T031, chọn mẫu rồi reload','Giữ INHERITED và tải được DOCX')
add('02','schema','verify.py','Kiểm tra JSON mẫu và tạo bản Review','Schema hợp lệ và Review có 8 US')
add('04','smoke','index.html','Áp dụng mẫu, lưu, mở lại trong DOM mô phỏng','Sáu tab hiển thị, có mẫu riêng')
add('07','flow','dynamic-form.js','Đổi hình thức nạp, chọn Khác, chốt hai mốc','Bỏ điều kiện ẩn và giữ phần BA')
add('13','studio','studio.py','Thay ảnh, ký, lưu ZIP và nhập kho trống','Hai phiên bản ảnh được khôi phục')
add('09','browser','test_studio.py','Edge vẽ khung, khóa, thay ảnh, so sánh mock','Khung lưu đúng, bảo vệ dòng và chặn duyệt cũ')
add('05','catalog','configuration.py','Duyệt 30 bộ câu trả lời hợp lệ và tìm mẫu','Có Given When Then, quy tắc, 7 US Server')
add('06','business','validation.py, app.py','Đổi ngày, tỷ lệ, mốc, tham chiếu, cách nhận và số lượt','Chặn sai biên và sinh đúng hành vi nhận')
add('08','mock_ai','vision.py, engine.py','Mock lỗi HTTP, dữ liệu sai, crop và đổi context','Giữ dự án, đổi cache, tính đúng đơn giá thử')
add('15','performance','studio.py, app.py','Đóng gói 30/50/100 US rồi mở và xuất','Bảo toàn JSON và số ảnh. Ghi thời gian')
add('01','startup','start.bat, app.py','Chiếm cổng, khởi động lại trong đường dẫn có dấu','Dùng cổng khác, HTTP trả BA Studio')
add('09','images','studio.js','Upload 4 định dạng, zoom, kéo khung, cắt, tải lại','Đúng tọa độ, giữ ảnh và trạng thái')
add('13','recovery','index.html, studio.js','Sửa hai tab, đầy bộ nhớ, mock trùng nút và nhập ZIP thiếu ảnh','Có cảnh báo, tách hai nút, giữ dự án')
for n,(name,desc) in enumerate(zip(['T031','T028','T037','Server','Birthday','Change'],['T031 thật, xác nhận gói và thiết kế XLSX','T028 VIP 5 mốc','T037 VIP 6 mốc','T037 Server và ảnh DOCM','Sinh nhật mới, lưu ZIP','Mở kho mới, đổi số ngày, ảnh và loại mời bạn']),1):
 status='PASS' if 'RESULT '+name+' PASS' in (a/'logs/journeys.log').read_text('utf8') else 'FAIL'
 add('14','journeys','journeys.py',f'E2E-{n:02} • '+desc,'Xuất nháp và chính thức có ảnh, đúng tên và bảng UI',status)
add('15','test-results/clean.json','package.py','Giải nén bản sạch, chạy lại 10 nhóm','Không phụ thuộc trạng thái người dùng','PASS' if len(clean)==10 and all(r[0]=='PASS' for r in clean.values()) else 'FAIL')
docs=json.loads((a/'test-results/documents.json').read_bytes())
add('12','test-results/documents.json','check_documents.py','Mở DOCX, kiểm tra PDF từ Word','15 bản có tiêu đề, không có trang rỗng hoặc khối ngoài trang','PASS' if len(docs)==15 and all(not v[3] and not v[4] for v in docs.values()) else 'FAIL')
for phase,src,test,goal in [
 ('08','engine.py','OpenAI thật','Độ chính xác đề xuất theo Order'),
 ('10','vision.py','Vision thật','OCR, sai khác PC và Mobile, chi phí'),
 ('04','logic.json','So chéo sáu cặp mẫu nghiệp vụ','Không mang số liệu cũ qua dự án mới'),
 ('06','validation.py','Đối chiếu đủ 25 tổ hợp ngữ nghĩa','Có căn cứ BA cho mọi cảnh báo'),
 ('09','studio.js','Ctrl+V từ clipboard hệ điều hành và gộp nhiều vùng chồng','Không mất khung khi gộp'),
 ('11','document_generator.py','Review từng AC và BR với Vận hành','Đủ ngoại lệ và quy tắc được xác nhận'),
 ('12','app.py','Đọc thủ công từng trang toàn bộ bản xuất','Không chồng chữ hoặc tách nội dung khó đọc'),
 ('14','journeys.py','Chạy toàn bộ 6 luồng ở từng kích thước và mọi nút','Đủ ma trận 24 tổ hợp và thao tác')]:
 blocked=len(cases)<24
 add(phase,'Thiếu phê duyệt API' if blocked else 'Chưa kiểm tra đầy đủ',src,test,goal,'BLOCKED' if blocked else 'SKIPPED')
issues=[
('P1','app.py','Khởi chạy khi cổng bận','Ứng dụng dừng','Cổng cố định và WinError 10013','Chọn cổng kế tiếp và in URL',12),
('P1','engine.py','Tên Landing và tên game ở hai hàng, ngày kiểu Excel','Tên bị ghi đè, ngày không so được','Dùng chung khóa và chuỗi datetime','Ưu tiên tên Landing và chuẩn hóa ngày',9),
('P1','app.py','Đặt điểm danh 7 ngày trong 5 ngày','Thiếu cảnh báo','Chỉ so với window','So ngày lịch bao gồm hai đầu',9),
('P1','app.py','Sinh BR có US_999, SCR_888 và UI_777','Bỏ qua tham chiếu sai','Chỉ đọc AC và BR thủ công','Kiểm tra nội dung ghép và UI',9),
('P1','document_generator.py','Chọn người chơi bấm nhận ở gói nạp','AC tự cộng ngay','Câu mẫu cố định','Sinh AC theo cách nhận',9),
('P1','validation.py','Sửa mệnh giá trong bảng sau duyệt','Không phát hiện nhãn khác','Chỉ so số lượt','Đối chiếu cả nhãn gói',9),
('P1','studio.js','Đặt Khác và quy định VH rồi gọi Vision','Thiếu nội dung xác nhận','Chỉ gửi giá trị thô','Gửi nội dung riêng, trạng thái, ghi chú',14),
('P1','studio.js','Áp dụng hai đề xuất cùng tên','Dòng sau thay dòng trước','Tìm dòng theo tên duy nhất','Ghép theo khung khi có thể, tách nếu mơ hồ',14),
('P1','index.html','Hai tab chỉnh cùng bản lưu','Ghi đè thay đổi tab trước','Ghi localStorage vô điều kiện','So với lần lưu trước, cảnh báo lưu ZIP',14),
('P2','vision.py','Mock cells là chuỗi 7 ký tự','Nhận cấu trúc sai','Chỉ kiểm tra độ dài','Kiểm tra kiểu danh sách và lựa chọn',10),
('P2','validation.py','Nhập chuỗi 5000 chữ số','Lỗi chuyển kiểu int','Thiếu giới hạn chuyển đổi','Kiểm tra độ dài trước khi chuyển',9),
('P2','app.py','Hai mốc VIP cùng mã','Bỏ qua trùng lặp','Chưa so mã','Phát hiện mã lặp',9),
('P2','app.py','Xuất bảng AC dài trên Word','Nhiều dòng vỡ sang trang','Các cột rộng bằng nhau','Mở rộng cột GWT và lặp tiêu đề',22),
('P2','test_studio.py','Điền mô tả rồi vẽ trên Edge','Assertion khung thất bại','Canvas ngoài viewport','Cuộn canvas vào vùng nhìn thấy',7),
('P2','test.py','Chạy --browser và tải Word','Không tìm được nút xuất','Vẫn chọn vị trí cũ','Chọn tab xuất thứ bảy và Edge',2)]
bugs=[[f'B{i:02}',sev,file,step,fix,actual,why,fix,cases[num-1][0],cases[num-1][5]] for i,(sev,file,step,actual,why,fix,num) in enumerate(issues,1)]
tables=[['02_REQUIREMENTS_TRACEABILITY_MATRIX',['Mã','Phase','Yêu cầu kiểm tra','Mã nguồn','Ca thử','Kết quả','Bằng chứng trong artifacts'],[[f'R{i:02}',r[1],r[3],r[2],r[0],r[5],r[6]] for i,r in enumerate(cases,1)],[10,10,48,30,11,14,34]],['03_TEST_CASES',['Mã','Phase','Module','Dữ liệu và thao tác','Kỳ vọng','Kết quả','Bằng chứng hoặc lý do'],cases,[10,10,26,43,45,14,31]],['04_BUG_REPORT',['Bug','Mức','File','Điều kiện và tái hiện','Kỳ vọng','Thực tế trước sửa','Nguyên nhân','Xử lý','Test','Retest'],bugs,[9,8,26,36,36,32,32,36,10,12]]]
(a/'test-results/tables.json').write_text(json.dumps(tables,ensure_ascii=False),'utf8')
