from app import *
from openpyxl import Workbook
from backend.validation import problems
from backend.configuration import fields
w=Workbook();s=w.active
for row in [['Tên Landing','Mừng Sinh Nhật Game'],['Tên game','QA'],['Bắt đầu sự kiện',datetime.datetime(2026,12,25)],['Kết thúc sự kiện',datetime.datetime(2026,12,20)],['Nền tảng','PC'],['Đăng nhập','Đăng ký nhân vật'],['Điểm danh 14 ngày'],['Chia sẻ sự kiện'],['Mời bạn'],['Nạp tích lũy'],['Quay thưởng'],['Đổi điểm'],['Lịch sử nhận quà'],['Đổi điểm'],['=1+2'],['A&B\nViệt']]:s.append(row)
s.merge_cells('A16:C16')
p=Path('tests/fixtures/Sinh nhật.xlsx');w.save(p)
Path(os.environ['QA_ART'],'test-results',p.name).write_bytes(p.read_bytes())
d=analyze(p.read_bytes(),p.name)
s['B5']=0;s['C5']='PC';s['D5']=0;s['E5']='App'
w.save('flags.xlsx')
assert not analyze(Path('flags.xlsx').read_bytes(),'flags.xlsx')['meta']['Nền tảng']['value']
assert d['meta']['Tên']['value']=='Mừng Sinh Nhật Game' and d['meta']['Nền tảng']['value']=='PC'
assert {2,4,8,10,11,14,24,23,27}<={f['key'] for f in d['features']}
assert sum(f['key']==23 for f in d['features'])==1
assert d['sheets'][0]['merged'] and d['sheets'][0]['rows']['15'][0]['value']=='=1+2'
assert 'Ngày kết thúc trước ngày bắt đầu' in gaps(d)
for rates in [[99],[100],[101],[-1,101],[50,50]]:
 d['tables']=[dict(title='Xác suất',rows=[[str(x)+'%'] for x in rates])]
 assert any('Tỷ lệ' in e for e in gaps(d))==(rates not in [[100],[50,50]])
d['tables']=[dict(title='Mốc VIP',rows=[['A','1'],['B','1']])]
assert 'Trùng mốc VIP' in gaps(d)
f=next(f for f in d['features'] if f['key']==8)
for q in f['fields']:q.update(value='Không áp dụng',state='na')
q=f['fields'][1]
for v in ['0','1','-1','1.2','9'*5000,'',' ','7']:
 q.update(value=v,state='ba')
 assert bool(problems(f))==(v not in ['1','7'])
d['meta']['Bắt đầu']['value']='16/12/2026'
assert any('vượt thời gian sự kiện' in e for e in gaps(d))
doc=Document(io.BytesIO(word(d)))
assert 'tblHeader' in doc.tables[0]._tbl.xml
ac=next(t for t in doc.tables if t.cell(0,0).text=='AC ID')
assert ac.columns[2].width>ac.columns[0].width
out=generate(f);q['value']='14'
assert out['approved'][2][1]['value']=='7'
f['generated']=dict(ac='US_999',rules='SCR_888',ui='UI_777')
assert sum('Kiểm tra tham chiếu' in e for e in gaps(d))==3
for b in [b'',b'abc',b'PK123']:
 for fn in [parse,studio.unpack]:
  try:fn(b)
  except zipfile.BadZipFile:continue
  raise AssertionError()
assert prepare(dict(features=[dict(name='NA')],meta={}))['features'][0]['fields']
from backend.configuration import field
pkg=field('pkg_A',2,'Nạp 1 · số lượt',kind='number')
pkg.update(package='A',value='3',state='vh')
claim=field('claim',2,'Nhận quà')
g=dict(name='Gói nạp',fields=[pkg,claim],status='CONFIRMED')
for method,expected in [('Người chơi bấm nhận','When người chơi bấm nhận'),('Tự động cộng','Then tự động cộng 3 lượt')]:
 claim.update(value=method,state='vh')
 g['generated']=generate(g);g['approved']=g['generated'].pop('approved')
 assert expected in g['generated']['ac']
assert project_errors(dict(features=[g],tables=[dict(title='Gói nạp',rows=[['A','Nạp 2','1 lần','3']])]))
print('PASS Excel, ngày, xác suất, trùng VIP, biên, tham chiếu, migration, ZIP')
