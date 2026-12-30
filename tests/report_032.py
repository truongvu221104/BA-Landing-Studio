from pathlib import Path
import json,re,collections
base=Path('artifacts/v0.3.2')
final=base/'final'
read=lambda p:json.loads(p.read_bytes())
suite=read(final/'test-results/suite.json')
clean=read(base/'test-results/clean.json')
cases=[]
def record(code,phase,source,step,expect,actual,status,log):
 cases.append([code,str(phase),source,step,expect,actual,status,log])
def one(code,phase,key,source,step,expect):
 status,seconds=suite[key]
 record(code,phase,source,step,expect,f'{status} • {seconds} s',status,'final/logs/'+key+'.log')
def result(ok):return 'PASS' if ok else 'FAIL'
baseline=read(base/'baseline/artifacts/test-results/suite.json')
record('A01',16,'run_qa.py','Chạy source từ bản sao 0.3.1','Đủ 15 nhóm','%d nhóm đạt'%sum(s[0]=='PASS' for s in baseline.values()),result(len(baseline)==15 and all(s[0]=='PASS' for s in baseline.values())),'logs/baseline.log')
decisions=read(final/'test-results/decisions.json')
for code,name,inputs,level,expect,actual,status in decisions:
 record(code,17,'quality.py, app.py, validation.py',name+' • '+inputs,level+' • '+expect,actual,status,'final/test-results/decisions.json')
one('C26',17,'scope','engine.py','Đổi tên Order thật, gắn tên cũ cho tệp khác','Chỉ Order đúng phạm vi nhận xung đột')
one('C27',17,'output','document_generator.py','Chọn Excel, tham chiếu và Khác','Đúng lượt, mã nguồn AC/BR và chặn bản cũ')
one('D01',18,'flow','dynamic-form.js','Đổi trường cha, Khác, VH, nạp và tạo lại','Giữ nội dung BA, bỏ lựa chọn ẩn')
one('D02',18,'catalog','configuration.py','Duyệt bộ cấu hình 30 chức năng','Đủ cấu trúc Given When Then và câu trả lời')
one('D03',18,'smoke','index.html','Mở sáu tab, lưu và mở mẫu trong DOM mô phỏng','Bảo toàn liên kết và lưu thư viện')
log=(final/'logs/reuse.log').read_text('utf8')
for i,pair in enumerate(['T028 T037','T037 T028','T031 Birthday','Birthday T031','Server NewServer','Birthday Custom'],1):
 status=result('PASS '+pair in log and suite['reuse'][0]=='PASS')
 record('R0'+str(i),19,'index.html',pair.replace(' ',' → ')+' • gắn dữ liệu đánh dấu vào nguồn','Không sao chép thông số nguồn. Cho phép chọn nội dung đã sửa',status,status,'final/logs/reuse.log')
one('U01',20,'approved_text','app.py, engine.py','Đổi 14 ngày thành 7 ngày và ghi chú thủ công','Word bỏ đoạn Order cũ, giữ ghi chú mới')
one('U02',20,'schema','verify.py','Đọc JSON mẫu, tạo tài liệu có 8 US','Đúng schema và chặn bản thiếu quyết định')
one('I01',21,'mock_ai','engine.py, vision.py','Mock mạng lỗi, JSON sai, vùng cắt và cache','Không mất quyết định, tính đúng token giả lập')
one('I02',21,'ai_pipeline','ai_service.py','Gọi 4 yêu cầu giống nhau với 429 lần đầu','Một retry, ba lượt dùng cache')
one('I03',21,'studio','studio.js, studio.py','Mock so sánh hai ảnh, khóa dòng và khôi phục','Bảo toàn dòng khóa và hai phiên bản')
for n,t in [('04','Phân tích Order thật qua API'),('05','Đối chiếu OCR và hành vi qua Vision thật')]:
 record('I'+n,21,'OpenAI',t,'Đối chiếu nguồn với BA','Chưa có quyền và ngân sách','BLOCKED','08_AI_VALIDATION_REPORT.md')
one('P01',22,'startup','start.bat','Chiếm cổng, chạy hai lần trong đường dẫn Unicode','Chọn cổng khác và trả trang')
one('P02',22,'performance','app.py, studio.py','30/50/100 US và 10/30/50 UI','Khôi phục đúng ảnh và đo thời gian DOCX')
one('P03',22,'stability','tests/stability.py','Lặp import, tab, cấu hình, lưu, ảnh và xuất','Đúng số request, không mất dữ liệu')
soak=read(base/'performance/soak.json')
sr=read(base/'test-results/soak-targeted.json')['soak'][0] if (base/'test-results/soak-targeted.json').exists() else 'SKIPPED'
record('P04',22,'tests/stability.py','Edge thao tác tự động ít nhất một giờ','Không có lỗi và đảm bảo dữ liệu',f"{soak['elapsed']:.2f} s, {len(soak['errors'])} lỗi",sr,'performance/soak.json')
one('E00',23,'browser','test_studio.py','Edge vẽ khung, đổi ảnh, ZIP và mở lại','Đúng khung, trạng thái duyệt lại và khóa')
journeys=(final/'logs/journeys.log').read_text('utf8')
for i,(w,h) in enumerate([(1366,768),(1440,900),(1536,864),(1920,1080),(1280,720)]):
 for j,code in enumerate(['T031','T028','T037','Server','Birthday','Change'],1):
  status=result(f'RESULT {w} {code} PASS' in journeys and (final/f'traces/{w}-{code}-pass.zip').exists())
  record('E%02d'%(6*i+j),23,'journeys.py',f'{code} • {w} × {h} • cấu hình, VH giả lập, UI, lưu và tải lại','Khớp dữ liệu, hai DOCX, ảnh, không lỗi console',status,status,f'final/traces/{w}-{code}-pass.zip')
one('E31',23,'images','studio.js','Ảnh dài, ảnh hỏng, khung, crop và 6 chiều rộng','Cắt, di chuyển và phục hồi chính xác')
one('E32',23,'zoom','index.html','Edge 80%, 100%, 125% và 150%','Tỷ lệ thật xác minh qua devicePixelRatio, không tràn')
one('F01',24,'integrity','app.py, studio.js','JSON lỗi, ZIP mất mạng, nhập bản thiếu trường','Giữ dự án, báo lỗi và khôi phục')
one('F02',24,'recovery','index.html','Hai tab, quota, hai nút trùng tên, ZIP thiếu ảnh','Bảo vệ bản lưu và không gộp nhầm nút')
clip=read(base/'test-results/clipboard-targeted.json')['clipboard'][0]
record('F03',24,'clipboard_windows.py','Ctrl+C và Ctrl+V trên Windows với 3 chuỗi QA','Tiếng Việt, nhiều dòng và ký tự tab được giữ',clip,clip,'logs/clipboard.log')
docs=read(final/'test-results/documents.json')
record('F04',24,'check_documents.py','Render toàn bộ DOCX bằng Microsoft Word','Đúng số tệp, không có trang trắng hoặc khối vượt trang',f'{len(docs)} DOCX, {sum(x[0] for x in docs.values())} trang',result(len(docs)==63 and all(not x[3] and not x[4] for x in docs.values())),'final/test-results/documents.json')
trace=read(final/'test-results/traceability.json')
record('F07',24,'trace_documents.py','So 30 dự án đã lưu với Word cuối','Khớp nguồn, lựa chọn, ảnh và số lượt',str(len(trace))+' tài liệu',result(len(trace)==30 and not any(x['duplicates'] for x in trace.values())),'final/logs/traceability.log')
layout=read(final/'test-results/layout.json')
broken=sum(sum(v.values()) for v in layout.values())
record('F08',24,'app.py, studio.py','Đọc 60 PDF từ Word, kiểm STT, conditions và exception','Không tách giữa từ',str(broken)+' nhãn tách',result(len(layout)==60 and not broken),'final/test-results/layout.json')
record('F05',24,'Word','Đọc soát chữ và ngắt dòng từng trang ở tỷ lệ đầy đủ','Kiểm hết từng trang','Kiểm tự động và xem bố cục thu nhỏ, đọc mẫu ở tỷ lệ đầy đủ','SKIPPED','10_WORD_EXPORT_REPORT.md')
record('F06',24,'Nghiệp vụ','Nghiệm thu nội dung từng US, AC và BR','Vận hành xác nhận','Chưa có quyết định VH thật','BLOCKED','05_BUSINESS_VALIDATION.md')
record('Z01',25,'package.py','Giải nén, tạo venv mới, cài dependency và chạy 8 nhóm','Đủ 8 nhóm đạt',str(sum(x[0]=='PASS' for x in clean.values()))+' đạt',result(len(clean)==8 and all(x[0]=='PASS' for x in clean.values())),'test-results/clean.json')
bugs=[]
def bug(priority,key,component,steps,actual,reason,fix):
 row=next(r for r in cases if r[0]==key)
 bugs.append(['B%02d'%(len(bugs)+1),component,priority,{'P1':'Cao','P2':'Vừa','P3':'Thấp'}[priority],steps,row[4],actual,reason,component,fix,key,row[6],row[7]+' • logs/before-'+dict(C26='scope',R01='reuse',C27='output',U01='approved_text',I02='ai',F01='integrity',Z01='clean',F08='layout').get(key,'decisions')+'.log','Đóng' if row[6]=='PASS' else 'Mở'])
for i in (4,5,6,7,8,10,11,12,13,18,19,20,21,25):
 row=decisions[i-1]
 bug('P1' if i in (10,11,12) else 'P2',row[0],'quality.py',row[1]+' • '+row[2],'Thiếu thông báo cụ thể về '+row[4],'Thiếu kiểm tra kết hợp hoặc thông báo quá chung','Thêm '+row[3]+' • '+row[5])
bug('P1','C26','engine.py','Đổi tên XLSX hoặc gắn tên T031 cho Order khác','Áp nhầm tham chiếu','Dựa vào tên file và số lượt cố định','Đối chiếu tên, loại và dữ liệu mẫu đã lưu')
bug('P1','R01','index.html','Liên kết mẫu có dữ liệu đặc thù','Mang sang dữ liệu nguồn trong cả 6 cặp','Gán toàn bộ nội dung','Chỉ liên kết mặc định, chọn phần và sửa trước')
bug('P1','C27','app.py, document_generator.py','Sửa khối BR tự sinh nhưng giữ duyệt','Không phát hiện dữ liệu cũ','Chỉ so snapshot câu hỏi','Đối chiếu nội dung sinh và nguồn')
bug('P1','U01','engine.py, app.py','Đổi 14 thành 7 ngày','Word vẫn ghi 14 ngày tại Cấu hình','Đoạn Excel cũ cùng vai trò cấu hình','Tách đoạn nguồn khỏi quyết định')
bug('P2','I02','ai_service.py','Gửi 4 yêu cầu trùng với lỗi 429','Dừng ngay, chưa dùng cache Order','Gọi trực tiếp từng yêu cầu','Giới hạn retry và khóa cache theo nội dung')
bug('P1','F01','app.py, studio.js','Mở JSON có fields sai kiểu','Thay dự án hiện hành trước khi biết cấu trúc sai','Kiểm tra nông','Kiểm schema và kiểm dòng UI trước import')
bug('P2','Z01','index.html','Chạy images trên ZIP demo','Timeout tìm nút mẫu','Tên nút demo khác bản nội bộ','Đặt thông báo demo ngoài nút')
bug('P3','F08','app.py, studio.py','Đọc cột đầu UI và ghi chú AC trong PDF','STT và mã nguồn bị ngắt giữa từ','Thiếu chiều rộng sau khi trừ lề ô','Tăng độ rộng và giảm cỡ chữ mã nguồn')
tables=[['02_REQUIREMENTS_TRACEABILITY_MATRIX',['Yêu cầu','Phase','Phạm vi','Nguồn','Test','Kết quả','Bằng chứng'],[[f'REQ-{n:03}',r[1],r[3],r[2],r[0],r[6],r[-1]] for n,r in enumerate(cases,1)],[14,10,60,32,11,14,43]],['03_TEST_CASES',['Test','Phase','Module','Điều kiện và đầu vào','Kỳ vọng','Thực tế','Kết quả','Bằng chứng'],cases,[11,10,32,60,43,47,14,43]],['04_BUG_REPORT',['Bug','Module','Mức','Ưu tiên','Tái hiện','Kỳ vọng','Trước sửa','Nguyên nhân','Tệp','Xử lý','Test','Retest','Bằng chứng','Trạng thái'],bugs,[10,28,9,11,54,35,30,30,30,43,10,12,38,13]]]
for name,obj in [('tables',tables),('counts',dict(cases=collections.Counter(x[6] for x in cases),bugs=collections.Counter(x[2] for x in bugs)))]:
 (base/'test-results'/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
print(len(cases),len(bugs),collections.Counter(x[6] for x in cases))
