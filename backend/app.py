from backend import studio, quality, shared, storage
from ai import vision
from jsonschema import Draft202012Validator
from backend.validation import project_errors
from backend.document_generator import generate,combined
from backend.configuration import active,answer
from copy import deepcopy
from backend.engine import *
from backend.paths import FRONTEND_DIR, SCHEMA_FILE, SAMPLES_DIR
from docx import Document
from docx.shared import Pt,RGBColor,Inches
from docx.oxml import OxmlElement
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import unquote
import webbrowser,threading,datetime
validator=Draft202012Validator(json.loads(SCHEMA_FILE.read_bytes()))
def checked_import(d):
 d=prepare(d)
 error=next(validator.iter_errors(d),None)
 if error:raise ValueError('Dự án không hợp lệ tại '+'.'.join(map(str,error.absolute_path)))
 if 'Tên' not in d['meta']:raise ValueError('Thiếu tên dự án')
 uids=[f['uid'] for f in d['features']]
 if len(set(uids))!=len(uids):raise ValueError('Trùng mã chức năng')
 for s in d.get('screens',[]):
  for r in s['rows']:
   if not isinstance(r.get('cells'),list) or len(r['cells'])!=7 or not all(isinstance(v,str) for v in r['cells']) or not isinstance(r.get('boxes'),dict):
    raise ValueError('Dòng giao diện không hợp lệ')
   for box in r['boxes'].values():
    if len(box)!=4 or not (0<=box[0]<box[2]<=1000 and 0<=box[1]<box[3]<=1000):raise ValueError('Tọa độ vùng không hợp lệ')
  for pic in s['pics']:
   studio.path(pic['hash'])
   if not pic.get('id') or not isinstance(pic.get('history'),list):raise ValueError('Ảnh không hợp lệ')
  for question in s['questions']:
   if not isinstance(question.get('options'),list) or not isinstance(question.get('answer'),str):raise ValueError('Câu hỏi giao diện không hợp lệ')
 return d

def check_refs(text,fs,d,errors):
 screens=[s for s in d.get('screens',[]) if not s.get('skip')]
 for typ,num in re.findall(r'(US|SCR|UI)_(\d+)',text):
  idx=int(num) if len(num)<10 else 0
  if not 1<=idx<=(len(screens) if typ=='UI' else len(fs)) or (
      typ=='SCR' and any(fs[idx-1].get('uid') in s['links'] for s in screens)):
   errors.append('Kiểm tra tham chiếu '+typ+'_'+num)

def gaps(d):
 excluded={f.get('uid') for f in d['features'] if f['status']=='NOT_APPLICABLE' and f.get('uid')}
 errors=quality.blockers(d)+project_errors(d)+[q['question'] for q in d['issues'] if q.get('owner') not in excluded and not q['answer'].strip()]
 fs=[f for f in d['features'] if f['status']!='NOT_APPLICABLE']
 if not fs:errors.append('Chưa chọn chức năng')
 for k,x in d['meta'].items():
  if not x['value'].strip():errors.append('Thiếu '+k)
 try:
  a,b=[datetime.datetime.strptime(d['meta'][x]['value'],'%d/%m/%Y') for x in ['Bắt đầu','Kết thúc']]
  if a>b:errors.append('Ngày kết thúc trước ngày bắt đầu')
  else:
   for f in fs:
    if f['key'] not in (8,9):continue
    for q in active(f):
     if q['id']=='days' and answer(q).isdecimal() and len(answer(q))<=4300 and int(answer(q))>(b-a).days+1:
      errors.append('Số ngày cần đạt vượt thời gian sự kiện • '+f['name'])
 except (ValueError,KeyError):pass
 for f in fs:
  if f['status']!='CONFIRMED' or not all(combined(f,x).strip() for x in ['name','actor','goal','benefit','ac','rules']):errors.append('Chưa đủ nội dung hoặc chưa duyệt '+f['name'])
  check_refs('\n'.join(combined(f,k) for k in ('ac','rules','ui')),fs,d,errors)
 for s in d.get('screens',[]):
  if not s.get('skip'):
   for row in s['rows']:check_refs(row['cells'][5],fs,d,errors)
 for t in d['tables']:
  if t['title']=='Mốc VIP':
   ids=[r[1].strip().casefold() for r in t['rows']]
   if len(ids)!=len(set(ids)):errors.append('Trùng mốc VIP')
  if t['title']=='Xác suất':
   try:
    rates=[float(r[-1].rstrip('%')) for r in t['rows']]
    if not all(0<=v<=100 for v in rates) or abs(sum(rates)-100)>.00001:errors.append('Tỷ lệ phải nằm trong 0–100% và có tổng 100%')
   except ValueError:errors.append('Kiểm tra định dạng tỷ lệ')
 return errors+studio.problems(d)
def word(d,final=False):
 d=deepcopy(d)
 issues=gaps(d)
 for f in d['features']:
  if f.get('generated'):
   if f.get('orderExcerpt') and f.get('config')==f['orderExcerpt']:
    f['config']='Xem bảng quyết định nghiệp vụ bên dưới.'
   for k in ('rules','ac','ui'):f[k]=combined(f,k)
 if final and issues:raise ValueError('\n'.join(issues))
 doc=Document();doc.styles['Normal'].font.name='Arial';doc.styles['Normal'].font.size=Pt(10)
 h=doc.add_heading
 def table(headers,rows):
  t=doc.add_table(rows=0,cols=len(headers));t.style='Light Shading Accent 1'
  widths={'AC ID':[.65,1.25,2.90,1.20],'User Story':[1.4,4.6],'US ID':[.7,.95,1.95,1.05,1.35],
          'Nội dung':[1.6,2.95,1.45],'STT':[.48,4.32,1.20] if len(headers)==3 else [.48,1.2,1.05,2.12,1.15]}
  sizes=widths.get(headers[0],[6/len(headers)]*len(headers))
  t.autofit=False
  for col,size in zip(t.columns,sizes):col.width=Inches(size)
  for idx,row in enumerate([headers]+rows):
   tr=t.add_row()
   if not idx:tr._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
   if max(map(lambda v:len(str(v)),row),default=0)<600:tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
   for column,(c,v,size) in enumerate(zip(tr.cells,row,sizes)):
    c.text=str(v)
    for p in c.paragraphs:
     p.paragraph_format.space_after=Pt(2)
     for run in p.runs:run.font.size=Pt(8 if idx and headers[-1]=="Ghi chú" and column==len(headers)-1 else 9)
  doc.add_paragraph().paragraph_format.line_spacing=Pt(4)
 doc.sections[0].header.paragraphs[0].text='BA LANDING     /     '+('ĐÃ DUYỆT' if final else 'BẢN NHÁP • CẦN KIỂM TRA')
 h(d['meta']['Tên']['value'],0)
 table(['Phiên bản','Ngày xuất','Thay đổi','Người duyệt'],[['1.0' if final else '0.1',datetime.date.today(),'Tạo từ Order',d.get('reviewer','')]])
 doc.add_paragraph('Mục lục',style='Heading 2')
 doc.add_paragraph('1. Tổng quan tài liệu   •   2. Tài liệu và thuật ngữ   •   3. User Story và đặc tả   •   Phụ lục   •   Nhật ký làm rõ')
 h('1. Tổng quan tài liệu',1)
 doc.add_paragraph('Đặc tả chức năng phục vụ phát triển, kiểm thử và nghiệm thu Landing.')
 table(['Thông tin','Giá trị','Nguồn'],[[k,v['value'] or 'Chờ xác nhận',v['source']] for k,v in d['meta'].items()])
 h('2. Tài liệu và thuật ngữ',1);doc.add_paragraph(d['file']+'\nUID – Mã người dùng • AC – Tiêu chí nghiệm thu • SCR – Màn hình')
 for i,s in enumerate(d['sheets'],1):doc.add_paragraph(f"S{i}   {s['name']}")
 fs=[f for f in d['features'] if f['status']!='NOT_APPLICABLE']
 h('3.1 Danh sách User Story',1)
 table(['US ID','Epic','User Story','Actor','Trạng thái'],[[f'US_{i:03}',f['mode'],f['name'],f['actor'],f['status']] for i,f in enumerate(fs,1)])
 for i,f in enumerate(fs,1):
  h(f"3.2.{i}   US_{i:03} • "+f['name'],1).paragraph_format.page_break_before=True
  ids=f.get('generated',{}).get('sourceIds',[])
  def trace(k,j):
   automatic=f.get('generated',{}).get(k,'').splitlines()
   offset=len(f[k].splitlines())-len(automatic)
   n=j-offset-1
   if 0<=n<len(ids):return ids[n]
   if n>=len(ids) and k=='rules' and f.get('vh'):return 'VH'
   return ''
  table(['User Story',f['name']],[[a,f[b]] for a,b in [('As a','actor'),('I want to','goal'),('So that','benefit'),('References','reference'),('Nguồn','source'),('Cấu hình','config')]])
  if 'fields' in f:
   h('Quyết định nghiệp vụ',2)
   table(['Nội dung','Kết quả','Nguồn / ghi chú'],[[q['label'],answer(q) or 'Chờ xác nhận',' · '.join(filter(None,[q['source'],{'vh':'VH đã chốt','order':'Từ Order','ba':'BA đã chọn','waiting':'Chờ VH','conflict':'Mâu thuẫn'}.get(q['state']),q.get('note','')]))] for q in active(f)])
   if f.get('generated'):doc.add_paragraph(f['generated'].get('flow',''))
  h('Acceptance Criteria',2)
  table(['AC ID','Tình huống','Given / When / Then','Ghi chú'],[[f'AC-{j:02}',r.partition('|')[0],r.partition('|')[2],trace('ac',j)] for j,r in enumerate(f['ac'].splitlines(),1)])
  h('Business Rules',2);table(['STT','Business rule','Ghi chú'],[[j,r,trace('rules',j)] for j,r in enumerate(f['rules'].splitlines(),1)])
  linked=[j for j,v in enumerate((v for v in d.get('screens',[]) if not v.get('skip')),1) if f.get('uid') in v['links']]
  if linked:
   doc.add_paragraph('Đặc tả giao diện · '+', '.join('UI_%03d'%j for j in linked))
   continue
  h(f'SCR_{i:03} • Web PC và Mobile Web',2)
  table(['STT','Tên trường','Định dạng','Mô tả','Ghi chú'],[[j]+r.split('|') for j,r in enumerate(f['ui'].splitlines(),1)])
 studio.append(doc,d,fs)
 h('Phụ lục • Cấu hình',1)
 for t in d['tables']:
  h(t['title'],2);table({'Gói nạp':['Nguồn','Gói','Giới hạn','Lượt'],'Xác suất':['Nguồn','Quà','Giới hạn','Loại','Tỷ lệ'],'Mốc VIP':['Nguồn','Mốc','Điều kiện','Tên','Quà']}[t['title']],t['rows'])
 if not final and issues:
  h('Các mục chưa duyệt',1)
  for error in issues:doc.add_paragraph(error)
 h('Nhật ký làm rõ',1);table(['Nội dung','Nguồn','Quyết định'],[[x['question'],x['source'],(x['answer'] or 'Chờ xác nhận')+(' · '+x['note'] if x.get('note') else '')] for x in d['issues'] if not any(f.get('uid')==x.get('owner') and x.get('owner') and f['status']=='NOT_APPLICABLE' for f in d['features'])])
 b=io.BytesIO();doc.save(b);return b.getvalue()
def server_sample():
 source='T037 Server mới · Word tham chiếu'
 data=dict(schema='1.0',file=source,features=[],tables=[],issues=[],sheets=[],decisions=[],ai='Tài liệu tham chiếu',
           meta={k:dict(value=v,source=source) for k,v in [('Tên','T037 · Server mới'),('Loại','Server mới'),('Bắt đầu',''),('Kết thúc',''),('Nền tảng','Web PC và Mobile Web')]})
 for x in library:
  if not x['source'].startswith('T037 Server ·'):continue
  f=feature(x['key'],x['source'].split(' · ')[1],x['source'],x['goal'],'Configure')
  f.update(reference=x['source'],actor=x['actor'],goal=x['goal'],benefit=x['benefit'],status='INHERITED',
           rules='\n'.join(' '.join(v.split()) for v in x['rules']),
           ac='\n'.join(' | '.join(' '.join(v.split()).replace('|','/') for v in pair) for pair in x['ac']),ui=x['ui'])
  if f['key']==16:
   data['issues'].append(dict(question='Tiêu đề ghi “NẠP LIÊN TIẾP 7 NGÀY” nhưng quy tắc cho phép nạp cách ngày. VH chốt tiêu đề và cách tính nào? Hãy đồng bộ tại Review US.',source=x['source'],answer=''))
  data['features'].append(f)
  prepare(data)
  for q in f['fields']:
   if q['id'] in x['preset']:q.update(value=x['preset'][q['id']],state='template',source=x['source'])
 return data

class Handler(BaseHTTPRequestHandler):
 def send(self,v,m='application/json',status=200):
  if not isinstance(v,bytes):v=json.dumps(v,ensure_ascii=False).encode()
  self.send_response(status);self.send_header('Content-Type',m);self.send_header('Content-Length',str(len(v)));self.end_headers();self.wfile.write(v)
 def handle(self):
  try:super().handle()
  except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):pass
 def do_GET(self):
  import re
  match=re.fullmatch(r'/(?:css|modules|js|assets/fonts)/[a-zA-Z0-9_-]+\.(css|js|woff2|woff)',self.path)
  if match:
   file=FRONTEND_DIR/self.path[1:]
   if not file.is_file():return self.send('Thiếu tài nguyên',status=404)
   return self.send(file.read_bytes(),{'css':'text/css;charset=utf-8','js':'text/javascript;charset=utf-8','woff2':'font/woff2','woff':'font/woff'}[match[1]])
  if self.path=='/studio.js':return self.send((FRONTEND_DIR / 'studio.js').read_bytes(),'text/javascript;charset=utf-8')
  if self.path.startswith(('/embedded/','/thumb/')):
   try:return self.send(*studio.embedded_asset(self.path.split('/',2)[2],self.path.startswith('/thumb/')))
   except (ValueError,OSError):return self.send('Thiếu ảnh Excel',status=404)
  if self.path.startswith('/asset/'):
   try:return self.send(studio.path(self.path[7:]).read_bytes(),'image/png')
   except Exception:return self.send('Thiếu ảnh',status=404)
  if self.path=='/dynamic-form.js':return self.send((FRONTEND_DIR / 'dynamic-form.js').read_bytes(),'text/javascript;charset=utf-8')
  if self.path=='/server-sample':return self.send(server_sample())
  if self.path=='/sample':return self.send(prepare(json.loads((SAMPLES_DIR / 'T031.json').read_text('utf8'))))
  if self.path=='/logic':return self.send(library)
  if self.path=='/favicon.ico':return self.send(b'','image/x-icon',204)
  if self.path.split('?')[0] not in ('/','/index.html'):return self.send('Không tìm thấy',status=404)
  self.send((FRONTEND_DIR / 'index.html').read_bytes(),'text/html;charset=utf-8')
 def do_POST(self):
  paid=False
  try:
   if self.headers.get('Origin')!=f'http://127.0.0.1:{self.server.server_port}':raise ValueError('Origin')
   n=int(self.headers['Content-Length'])
   if n<0 or n>100000000:raise ValueError('Tối đa 100 MB')
   b=self.rfile.read(n)
   if self.path=='/parse':
    x=analyze(b,unquote(self.headers['File']))
    storage.atomic(storage.HOME/'orders'/(x['projectId']+'.xlsx'),b)
    return self.send(x)
   if self.path=='/photo':return self.send(studio.upload(b))
   if self.path=='/unpack':return self.send(checked_import(studio.unpack(b)))
   d=json.loads(b)
   paid=self.path in ('/vision','/ai') or (self.path=='/shared' and d.get('op') in ('ai','metadata','advice'))
   if paid and self.headers.get('X-BA-Paid')!='approved':
    return self.send('Chưa cho phép sử dụng OpenAI API.',status=403)
   if paid:
    with ai_service.request_policy(int(self.headers.get('X-BA-Timeout','180')),int(self.headers.get('X-BA-Retries','0'))):
     if self.path=='/ai':return self.send(ai(d))
     if self.path=='/vision':return self.send(vision.analyze(d))
     return self.send(shared.service.request(d))
   if self.path=='/references':
    from backend.reference import checklist,match_screens,conflicts
    f=d['features'][int(self.headers['Feature'])]
    rows=match_screens(d,f)
    return self.send(dict(fields=checklist(f['key']),screens=rows,warnings=conflicts(f,rows)))
   if self.path=='/shared':
    try:return self.send(shared.service.request(d))
    except ValueError as err:return self.send(str(err) if type(err)==ValueError else 'Sai định dạng dữ liệu',status=400)
    except Exception:return self.send('Không đọc được dữ liệu. Kiểm tra cấu trúc tệp và quyền truy cập.',status=400)
   if self.path=='/local':
    allowed={'order','previous','custom','screenLibrary'}
    if not isinstance(d,dict) or not d.keys()<=allowed or not all(isinstance(v,str) for v in d.values()):raise ValueError('Sai bản sao')
    folder=storage.HOME/'backups'/'browser'
    target=folder/(storage.digest(b)+'.json')
    storage.atomic(target,b,True)
    if storage.read(target)!=b:raise ValueError('Không xác minh được bản sao')
    storage.atomic(storage.HOME/'workspace'/'browser.json',b)
    return self.send(True)
   if self.path=='/pack':return self.send(studio.pack(d),'application/zip')
   if self.path=='/estimate':return self.send(vision.estimate(d))
   if self.path=='/sign':
    s=d['screens'][int(self.headers['Screen'])]
    s['stamp']=studio.signature(s,d)
    errors=studio.problems(dict(d,screens=[s]))
    if errors:raise ValueError(' • '.join(errors))
    return self.send(s['stamp'])
   if self.path=='/stamps':return self.send([studio.signature(s,d) for s in d['screens']])
   if self.path=='/prepare':return self.send(checked_import(d))
   if self.path=='/generate':return self.send(generate(d))
   if self.path=='/review':return self.send(dict(blockers=gaps(prepare(d)),warnings=quality.review(d)))
   if self.path=='/check':return self.send(gaps(prepare(d)))
   if self.path not in ('/draft','/final'):raise ValueError('Sai đường dẫn')
   output=word(prepare(d),self.path=='/final')
   storage.atomic(storage.HOME/('exports' if self.path=='/final' else 'drafts')/(storage.digest(output)+'.docx'),output)
   self.send(output,'application/octet-stream')
  except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):return
  except Exception as ex:self.send(ai_service.message(ex) if paid or self.path in ('/vision','/ai','/estimate') else str(ex),status=400)
def main():
 storage.migrate_assets()
 port=int(os.getenv('BA_PORT','8765'))
 for candidate in [port,*range(port+1,min(port+11,65536)),0]:
  try:
   server=ThreadingHTTPServer(('127.0.0.1',candidate),Handler)
   break
  except OSError as exc:
   if not candidate or (exc.errno not in (98,48,10048) and getattr(exc,'winerror',None) not in (10013,10048)):raise
   print(f'Cổng {candidate} đang bận hoặc bị Windows giới hạn. Dữ liệu trình duyệt tách riêng theo cổng.',flush=True)
 url=f'http://127.0.0.1:{server.server_port}'
 print(url,flush=True)
 if 'test' not in os.sys.argv:threading.Timer(1,webbrowser.open,args=[url]).start()
 server.serve_forever()


if __name__ == '__main__':
    main()
