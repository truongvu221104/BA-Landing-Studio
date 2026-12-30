from app import *
from backend.configuration import fields
from unittest.mock import patch
d=json.loads(Path('data/samples/T031.json').read_bytes())
f=next(f for f in d['features'] if f['key']==13)
for q in f['fields']:
 if q['state']=='conflict':
  assert q['options'] in [['10','3'],['100','10']]
  q.update(state='waiting',value='')
 elif 'package' not in q:q.update(state='na',value='Không áp dụng')
for option in [0,1,2]:
 for q in f['fields']:
  if q.get('detail'):
   q.update(state='vh',value=q['options'][option] if option<2 else 'Khác',other='17')
   for t in d['tables']:
    if t['title']=='Gói nạp':
     for r in t['rows']:
      if r[0]==q['package']:r[-1]=answer(q)
 f['generated']=generate(f);f['approved']=f['generated'].pop('approved')
 for q in active(f):
  if 'package' in q:
   assert q['label']+' — '+answer(q) in f['generated']['rules']
   assert answer(q)+' lượt' in f['generated']['ac']
 assert f['generated']['sourceIds']==[q['id'] for q in active(f) if q['state']!='na']
 doc=Document(io.BytesIO(word(d)))
 assert any('pkg_' in c.text for t in doc.tables for row in t.rows for c in row.cells)
f['generated']['rules']='Giá trị cũ'
assert any('không khớp cấu hình' in e for e in gaps(d))
print('PASS Excel, reference, custom, source IDs, stale BR')
