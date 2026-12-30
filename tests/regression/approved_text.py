"""Do not publish the old excerpt as the selected configuration."""
from app import *
d=analyze(Path('tests/fixtures/Sinh nhật.xlsx').read_bytes(),'QA.xlsx')
f=next(f for f in d['features'] if f['key']==8)
assert '14 ngày' in f['config']
for q in f['fields']:
 q.update(state='na',value='Không áp dụng')
 if q['id']=='days':q.update(state='vh',value='7')
f['generated']=generate(f);f['approved']=f['generated'].pop('approved')
def config_row():
 doc=Document(io.BytesIO(word(d)))
 t=next(t for t in doc.tables if t.cell(0,0).text=='User Story' and t.cell(0,1).text==f['name'])
 return t.rows[-1].cells[1].text
assert '14 ngày' not in config_row()
assert '14 ngày' in f['config']
f['config']='Nội dung BA nhập tay'
assert config_row()==f['config']
print('PASS preserved original Order and manual configuration, no stale excerpt')
