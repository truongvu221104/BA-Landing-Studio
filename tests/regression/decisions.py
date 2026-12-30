from app import *
from backend.configuration import field
import json
from pathlib import Path
results=[]
def scenario(n,expected,key=8,vals=None,table=None,**extra):
 d=dict(meta={k:dict(value=v,source='QA') for k,v in [('Tên','QA'),('Bắt đầu','01/01/2027'),('Kết thúc','05/01/2027')]},features=[],issues=[],tables=[table] if table else [],sheets=[],file='QA')
 f=dict(name=names[key-1],key=key,status='CONFIRMED',uid='qa',fields=[],actor='QA',goal='QA',benefit='QA',ac='Given A When B Then C',rules='QA',ui='',config='',reference='',source='QA',mode='New')
 d['features'].append(f)
 for k,v in (vals or {}).items():
  q=field(k,0,k,kind='number' if k in ('days','turns','window') else 'radio')
  q.update(value=v,state='vh')
  f['fields'].append(q)
 f.update(extra)
 if n==1:d['meta']['Kết thúc']['value']='01/01/2026'
 if n==22:
  f['approved']=[f['name'],'',deepcopy(f['fields'])];f['generated']=dict(rules='QA',ac='QA')
  f['fields'][0]['value']='14'
 errors=gaps(d)
 warnings=[]
 try:
  from backend.quality import review
  warnings=review(d)
 except ImportError:pass
 severity='WARNING' if n in (5,6,7,8,13,18,19,20,21,25) else 'BLOCKER'
 actual=next((s for s in (warnings if severity=='WARNING' else errors) if expected.lower() in s.lower()),'')
 result=['C%02d'%n,f['name'],str([vals,table,extra,d['meta']['Kết thúc']['value']]),severity,expected,actual,'PASS' if actual else 'FAIL']
 print(result[0],result[-1],actual,flush=True);results.append(result)
def vip(*rows):return dict(title='Mốc VIP',rows=list(rows),ascending=True)
scenario(1,'trước ngày')
scenario(2,'vượt thời gian',vals={'days':'7'})
scenario(3,'vượt thời hạn',vals={'days':'5','window':'3'})
scenario(4,'bỏ lỡ',vals={'progress':'Liên tiếp','miss':''})
scenario(5,'mỗi ngày',vals={'frequency':'Một lần mỗi ngày'},rules='Cho phép nhận nhiều lần mỗi ngày')
scenario(6,'tự động',vals={'claim':'Tự động cộng'},ac='Người chơi bấm nhận')
scenario(7,'thiếu phần thưởng',vals={'claim':'Tự động cộng','reward':''})
scenario(8,'số lượng',vals={'reward':'Quà ingame'},rules='Phần thưởng giới hạn')
scenario(9,'Trùng mốc VIP',18,table=vip(['A','1','20'],['B','1','30']))
scenario(10,'mốc VIP không hợp lệ',18,table=vip(['A','-1','20']))
scenario(11,'tăng dần',18,table=vip(['A','1','30'],['B','2','20']))
scenario(12,'trùng mệnh giá',13,table=dict(title='Gói nạp',rows=[['A','Nạp 4.250 OnG','1','10'],['B','Nạp 4250 OnG','1','3']]))
scenario(13,'mệnh giá tham chiếu',13,table=dict(title='Gói nạp',rows=[['A','Nạp 425 OnG','1','1']]),rules='Nạp 4.250 OnG nhận 3 lượt')
scenario(14,'nguyên dương',24,{'turns':'-2'})
scenario(15,'nguyên dương',24,{'turns':'1.2'})
for i,r in [(16,'101%'),(17,'99%')]:scenario(i,'tỷ lệ',24,table=dict(title='Xác suất',rows=[['A',r]]))
scenario(18,'nguồn lượt',24,{'turn':'Một lượt'})
scenario(19,'nhiều lần',13,{'limit':'Một lần trong sự kiện'},rules='Được nhận nhiều lần')
scenario(20,'nguồn máy chủ',4,{'account':['Máy chủ']})
scenario(21,'nhân vật',4,{'account':['Nhân vật']})
scenario(22,'duyệt lại',vals={'days':'3'})
scenario(23,'chưa chốt',vals={'claim':'Khác'})
scenario(24,'SCR_999',ac='Xem SCR_999')
scenario(25,'AC và BR',rules='Không cho nhận bù',ac='Cho phép nhận bù')
Path(os.environ['QA_ART'],'test-results','decisions.json').write_text(json.dumps(results,ensure_ascii=False,indent=1),'utf8')
assert all(r[-1]=='PASS' for r in results)
