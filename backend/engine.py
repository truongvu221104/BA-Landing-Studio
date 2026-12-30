from ai import ai_service
from backend.configuration import prepare
from backend import studio
from uuid import uuid4
from ai.prompts import prompt,suggestions
import datetime
import json,re,io,os,urllib.request,zipfile
from pathlib import Path
from functools import lru_cache
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from sklearn.feature_extraction.text import TfidfVectorizer
from backend.paths import LOGIC_FILE, SAMPLES_DIR
library=json.loads(LOGIC_FILE.read_text('utf8'))
names='Xem Landing|Đăng nhập|Đăng xuất|Đăng ký nhân vật|Thông tin nhân vật|Thể lệ|Tải game|Điểm danh|Đăng nhập hằng ngày|Chia sẻ sự kiện|Mời bạn|Tham gia nhóm|Nạp đúng gói|Nạp tích lũy|Nạp đầu|Nạp theo ngày|Điều kiện VIP|Mốc VIP|Nhận quà VIP|Nhận quà theo mốc|Nhận Giftcode|Nhận quà ingame|Đổi điểm|Quay thưởng|Mở quà ngẫu nhiên|Lật thẻ|Lịch sử nhận quà|Lịch sử nhận lượt|Lịch sử code|Sao chép code'.split('|')
aliases={1:'tên landing|tên game',4:'đăng ký.*nhân vật|chọn server',8:'điểm danh',9:'đăng nhập mỗi ngày',10:'loan tin|chia sẻ ngay',12:'join group',13:r'nạp [\d.,]+ ong',14:'tích nạp',15:'nạp lần đầu',17:'event vip',18:'mốc nạp',19:'quà mốc vip',22:'quà gửi ingame',24:'vòng quay may mắn',25:'mở [15] lượt',29:'lịch sử giftcode'}
@lru_cache(maxsize=256)
def _rank(q,content):
 return tuple(rank(q,[dict(source=s,goal=g,rules=r) for s,g,r in content]))
def rank(q,lib=library):
 if lib is library:return list(_rank(q,tuple((x['source'],x['goal'],tuple(x['rules'])) for x in lib)))
 if not lib:return []
 m=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5)).fit_transform([q]+[x['source']+' '+x['goal']+' '+' '.join(x['rules']) for x in lib])
 scores=(m[1:]@m[0].T).toarray().ravel()
 return [lib[i]['source'] for i in scores.argsort()[::-1][:3] if scores[i]>.04]
def parse(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  if sum(x.file_size for x in z.infolist())>450000000: raise ValueError('File giải nén quá lớn')
 w=load_workbook(io.BytesIO(data),keep_links=False)
 sheets=[]
 for s in w:
  rows={}
  if s.max_row*s.max_column>2000000:raise ValueError('Sheet quá lớn')
  for row in s.rows:
   for c in row:
    if c.value is None and not c.comment and not c.hyperlink:continue
    v=c.value
    if isinstance(v,datetime.datetime) and not v.time().isoformat().strip('0:'):v=v.strftime('%d/%m/%Y')
    if isinstance(v,(float,int)) and '%' in c.number_format:v=f'{v*100:.6f}'.rstrip('0').rstrip('.')+'%'
    a=dict(cell=c.coordinate,value=str(v if v!=None else ''),format=c.number_format)
    if c.comment:a['comment']=c.comment.text
    if c.hyperlink:a['link']=c.hyperlink.target
    if c.font.color:a['color']=str(c.font.color.value)
    rows.setdefault(str(c.row),[]).append(a)
  embedded=[]
  for img in s._images:
   anchor=getattr(img.anchor,'_from',None)
   cell=get_column_letter(anchor.col+1)+str(anchor.row+1) if anchor else '?'
   try:
    raw=img._data()
    embedded.append(dict(cell=cell,hash=studio.store_embedded(raw)))
   except (ValueError,OSError,studio.Image.DecompressionBombError) as exc:
    embedded.append(dict(cell=cell,error=str(exc)))
  sheets.append(dict(embedded=embedded,name=s.title,rows=rows,merged=list(map(str,s.merged_cells.ranges)),images=[get_column_letter(i.anchor._from.col+1)+str(i.anchor._from.row+1) for i in s._images if hasattr(i.anchor,'_from')]))
 return sheets
def feature(k,label,src,query,mode):
 matches=rank(query)
 exact=[x['source'] for x in library if x['key']==k]
 return dict(key=k,name=label,source=src,mode=mode if exact else 'New',matches=list(dict.fromkeys(exact+matches)),actor='Người dùng',goal=label,benefit='',ac='',rules='',config='',ui='',reference='',status='EXTRACTED')
from backend.quality import amount
@lru_cache(maxsize=32)
def references(title,kind):
 # Only match a known project and category; never infer scope from the uploaded filename.
 matches=[]
 for prefix in {x['source'].partition(' · ')[0] for x in library}:
  file=SAMPLES_DIR/(prefix+'.json')
  if not file.is_file():continue
  sample=json.loads(file.read_bytes())
  if any(sample['meta'][k]['value'].casefold()!=v.casefold() for k,v in [('Tên',title),('Loại',kind)]):continue
  for x in library:
   if x['key']!=13 or not x['source'].startswith(prefix+' · '):continue
   values={amount(label):count for label,count in re.findall(r'([\d.,]+ OnG)\s*[–—-]\s*(\d+) lượt',x.get('ui',''),re.I)}
   extras=[(f['key'],f['source']) for f in sample['features'] if f['status']=='SUGGESTED' and 'Word' in f['source']]
   matches.append((x['source'],values,extras))
 return matches if len(matches)==1 else []

def analyze(data,file):
 sheets=parse(data)
 d=dict(projectId=uuid4().hex,schema='1.0',file=file,sheets=sheets,features=[],issues=[],tables=[],meta={},decisions=[],ai='TF-IDF')
 fields=d['meta']
 def ask(q,src):d['issues'].append(dict(question=q,source=src,answer=''))
 def meta(k,v,s):
  fields[k]=dict(value=v,source=s)
  if s.startswith('S') and '!' in s:fields[k]['original']=v
 found={};alltext=[];refs=[]
 for i,s in enumerate(sheets,1):
  rates=[];packages=[];vip=[];prob=False
  for n,row in s['rows'].items():
   vals=[x['value'].strip() for x in row]
   line=' | '.join(vals); low=line.lower()
   src=f"S{i}!"+row[0]['cell']+':'+row[-1]['cell']
   alltext.append(low);refs.append(src)
   if low.startswith('tên landing'):meta('Tên',vals[0].partition(':')[2].strip() or next((v for v in vals[1:] if v),''),src)
   for label,key in [('tên game','Tên'),('người yêu cầu','Người yêu cầu'),('bắt đầu mở landing','Mở trang'),('bắt đầu sự kiện','Bắt đầu'),('kết thúc sự kiện','Kết thúc'),('cách xưng hô','Xưng hô'),('đơn vị tiền tệ','Tiền tệ')]:
    for j,v in enumerate(vals[:-1]):
     if v.lower().startswith(label) and not (key=='Tên' and key in fields):meta(key,vals[j+1],src)
   for j,v in enumerate(vals[:-1]):
    if v.lower().rstrip(':')=='nền tảng':
     choices=vals[j+1:]
     if choices[0] in ('0','1','True','False'):
      choices=[label for flag,label in zip(choices[::2],choices[1::2]) if flag in ('1','True')]
     if any(choices):meta('Nền tảng',', '.join(choices),src)
   if 'tỷ lệ' in low and 'tên quà' in low:prob=True;continue
   if prob:
    if vals[-1].endswith('%'):rates.append([src]+vals[1:]);continue
    prob=False
   if re.search(r'nạp [\d.,]+ ong',low) and len(vals)>=4:packages.append([src]+vals[1:4])
   if i==1 and len(vals)>=5 and vals[0].isdigit() and 'ong' in vals[2].lower():vip.append([src]+vals[1:5])
   if re.search('nhập tên nhiệm vụ|ví dụ:|copy hình ảnh|nhập thông tin',low):continue
   active=' '.join(v for j,v in enumerate(vals) if not(j and vals[j-1] in ['0','False'])).lower()
   if len(vals)==2 and vals[0].isdigit() and 'section' in low:continue
   for k,name in enumerate(names,1):
    if re.search(name.lower()+'|'+aliases.get(k,'(?!)'),active):
     found.setdefault(k,[]).append((src,line))
  for title,rows in [('Gói nạp',packages),('Xác suất',rates),('Mốc VIP',vip)]:
   if rows:d['tables'].append(dict(title=title,rows=rows))
  try:invalid=rates and abs(sum(float(r[-1][:-1]) for r in rates)-100)>.00001
  except ValueError:invalid=True
  if invalid:ask('Tổng xác suất khác 100%. Xác minh bảng quà.',rates[0][0])
 txt=' '.join(alltext)
 def sources(pattern):return ', '.join(r for r,l in zip(refs,alltext) if re.search(pattern,l))[:240]
 kind=next((v for v in ['landing sự kiện','event vip','server mới','đăng ký sớm','minigame'] if v in txt),'Khác')
 meta('Loại','Landing VIP' if kind=='event vip' else kind.capitalize(),sources(kind))
 if 'Tên' not in fields:meta('Tên',file,'Tên file')
 for a,b,q in [('tổng nạp','tổng tiêu','Xét tổng nạp hay tổng tiêu?'),('1 game','tất cả game','Xét một game hay toàn bộ game?'),('ingame','gift *code','Trả ingame hay giftcode cho từng sự kiện?'),('đăng ký sớm','landing sự kiện','Xác nhận loại Landing và các section thuộc phạm vi.'),('minh chủ võ lâm','samkok','Xác minh tên game và nội dung sao chép từ mẫu.'),('mời bạn','chia sẻ','Mời bạn có phải nhiệm vụ độc lập?')]:
  if re.search(a,txt) and re.search(b,txt):ask(q,sources(a+'|'+b))
 for k in ['Bắt đầu','Kết thúc','Nền tảng']:
  if k not in fields:meta(k,'','Chưa xác định');ask('Xác nhận '+k+' hoặc nêu lý do không áp dụng.',sources('thời gian|nền tảng|kết thúc'))
 for ref,reference_rows,extras in references(fields['Tên']['value'],fields['Loại']['value']):
  for t in d['tables']:
   if t['title']!='Gói nạp':continue
   for r in t['rows']:
    old=reference_rows.get(amount(r[1]))
    if old and old!=r[-1]:
     ask(f'{r[1]} nhận {r[-1]} lượt theo Excel hay {old} lượt theo {ref}?',r[0])
     d['issues'][-1]['referenceTurns']=old
  for k,source in extras:
   if k not in found:
    f=feature(k,names[k-1],source,names[k-1],'Configure')
    f['status']='SUGGESTED'
    d['features'].append(f)
 for k,ev in sorted(found.items()):
  f=feature(k,names[k-1],', '.join(x[0] for x in ev),names[k-1]+' '+ev[0][1], 'Configure' if k in [8,9,10,13,14,16] else 'Modify' if k==25 else 'Reuse')
  f['config']=min((x[1] for x in ev),key=len)[:500]
  for src,line in ev:
   if k in [10,11] and 'lần' in line and len(line)<120:f['config']=line
  f['orderExcerpt']=f['config']
  d['features'].append(f)
  if k in [8,10,13,25]:ask({8:'Điểm danh trên game hay Landing? Có reset chuỗi?',10:'Cộng lượt khi bấm hay sau khi chia sẻ thành công?',13:'Xét từng giao dịch hay cộng dồn? Tự cộng hay bấm nhận?',25:'Mở nhiều lượt khi thiếu lượt hoặc hết quà xử lý thế nào?'}[k],f['source'])
 from backend.knowledge import attach
 return attach(prepare(d))
def ai(d):
 key=os.environ.get('OPENAI_API_KEY')
 if not key:raise ValueError('Chưa cấu hình OPENAI_API_KEY')
 rows={f"S{i}!{n}":' | '.join(x['value'] for x in row) for i,s in enumerate(d['sheets'],1) for n,row in s['rows'].items()}
 from backend.reference import match_screens
 source_rows=set(rows)
 screens=[row for f in d['features'] for row in match_screens(d,f)]
 if screens:rows['screens']=screens[:15]
 references=[q['detail'][:400] for f in d['features'] for q in f.get('fields',[]) if q['id'].startswith('shared_') and q.get('detail')]
 if references:rows['references']=references[:10]
 decisions=[(f.get('rules','')+' '+f.get('generated',{}).get('rules','')+' '+f.get('vh',''))[:1000] for f in d['features'] if f.get('status')=='CONFIRMED']
 if decisions:rows['confirmed']=decisions[:15]
 if len(json.dumps(rows,ensure_ascii=False))>180000:raise ValueError('Order vượt giới hạn ngữ cảnh AI. Tách sheet liên quan để phân tích.')
 body=dict(model=os.getenv('BA_MODEL','gpt-4.1-mini'),response_format={'type':'json_object'},messages=[dict(role='system',content=prompt(names)),dict(role='user',content=json.dumps(rows,ensure_ascii=False))])
 req=urllib.request.Request('https://api.openai.com/v1/chat/completions',json.dumps(body).encode(),{'Authorization':'Bearer '+key,'Content-Type':'application/json'})
 obj,usage=ai_service.analysis(req)
 if not isinstance(obj,dict) or not isinstance(obj.get('features'),list):raise ValueError('AI trả sai cấu trúc')
 # Only prepare new or unconfirmed features. Old approved records can predate formVersion 2.
 def prepare_pending():
  pending=[f for f in d['features'] if f.get('status') not in ('CONFIRMED','NOT_APPLICABLE')]
  prepare(dict(d,features=pending))
 prepare_pending()
 for x in obj['features']:
  if not isinstance(x,dict) or not all(isinstance(x.get(k),str) for k in ['source','name','rules','ac']) or not x['name'].strip() or x['source'] not in source_rows:continue
  key=x.get('key',0)
  if type(key)!=int or not 0<=key<=len(names):continue
  f=next((v for v in d['features'] if (key and v['key']==key) or v['name'].casefold()==x['name'].casefold()),None)
  if f is None:
   f=feature(key,x['name'],x['source'],x['name']+' '+x['rules'],'New')
   f.update(status='SUGGESTED',rules=x['rules'],ac=x['ac'])
   d['features'].append(f)
   prepare_pending()
  if f['status'] in ('CONFIRMED','NOT_APPLICABLE'):continue
  for q in suggestions(x):
   if not any(v['label']==q['label'] or v['id']==q['id'] for v in f['fields']):f['fields'].append(q)
 d['aiUsage']=usage
 d['ai']=body['model']
 return d
