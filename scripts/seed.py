from docx import Document
import sys,json
from pathlib import Path
out=[]
for pattern,code,keys in [('02-T031*','T031',[1,2,4,8,10,9,13,25]),('04-T037*','T037 Server',[1,2,4,14,13,16,8])]:
 t=Document(next(Path(sys.argv[1]).glob(pattern))).tables
 for n,i in enumerate(j for j,x in enumerate(t) if x.cell(0,0).text.strip()=='User Story'):
  def rows(k):
   return [[c.text.strip() for c in r.cells] for r in t[k].rows[1:]]
  story=rows(i)
  out.append(dict(key=keys[n],version='1.0',source=code+' · '+t[i].cell(0,1).text,actor=story[0][1],goal=story[1][1],benefit=story[2][1],ac=[x[1:3] for x in rows(i+1)],rules=[x[1] for x in rows(i+2)]))
  screen=[]
  for j in range(i+3,len(t)):
   headers=[c.text.strip() for c in t[j].rows[0].cells]
   if headers[0]=='User Story':break
   if headers[1:5]==['Tên trường','Định dạng','Mô tả','Ghi chú']:
    for row in rows(j):
     screen.append(' | '.join(' '.join(v.split()).replace('|','/') for v in row[1:5]))
  out[-1]['ui']='\n'.join(screen)
  if code=='T037 Server':
   out[-1]['preset']={
    8:dict(claim='Người chơi bấm nhận',channel='Trong game',days='7',progress='Tích lũy',deadline='Trong ngày đạt điều kiện'),
    16:dict(claim='Người chơi bấm nhận',days='7',progress='Tích lũy',count='Tối đa một ngày hợp lệ mỗi ngày',deadline='Nhận bù trong thời hạn tham gia',window='14'),
    13:dict(payment='Đúng mệnh giá',claim='Người chơi bấm nhận'),
    14:dict(payment='Nạp tích lũy',multi='Nhận tất cả mốc đủ điều kiện')
   }.get(keys[n],{})
(Path(__file__).resolve().parents[1] / 'data' / 'logic.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
print(len(out),sum(len(x['ac']) for x in out),sum(len(x['rules']) for x in out))
