"""Independently compare released Word paragraphs with saved choices, without invoking the generator."""
from pathlib import Path
from zipfile import ZipFile
from docx import Document
from lxml import etree as et
import os,json,re,collections
root=Path(os.getenv('BA_QA_OUTPUT','artifacts/v0.3.2/final'))
def rows(t):
 return [[c.text.strip() for c in row.cells] for row in t.rows]
def decision(q):
 v=q['value'] if isinstance(q['value'],list) else [q['value']]
 return ', '.join((q['other'].strip() if x=='Khác' else x) for x in v if x).strip().replace('\n',' ').replace('|','/')
def ordered(f):
 selected={}
 for q in f['fields']:
  if q.get('when'):
   k,v=q['when']
   if v not in selected.get(k,[]):continue
  selected[q['id']]=q['value'] if isinstance(q['value'],list) else [q['value']]
  if q['state']!='na':yield q
def inspect(path):
 d=json.loads(ZipFile(path).read('project.json'))
 final=path.with_name(path.name.replace('-project.zip','-final.docx'))
 doc=Document(final)
 tabs=[rows(t) for t in doc.tables]
 fs=[f for f in d['features'] if f['status']!='NOT_APPLICABLE']
 us=[i for i,t in enumerate(tabs) if t[0][0]=='User Story']
 assert len(us)==len(fs) and len(tabs[2])-1==len(fs)
 assert len(set(f['uid'] for f in fs))==len(fs)
 stats=collections.Counter()
 for j,(f,i) in enumerate(zip(fs,us),1):
  entry=tabs[2][j]
  assert entry[0]==f'US_{j:03}' and entry[2]==f['name'] and entry[3]==f['actor']
  assert all(tabs[i][r][1]==f[k].strip() for r,k in [(1,'actor'),(2,'goal'),(3,'benefit'),(4,'reference'),(5,'source')])
  stats['US']+=1
  choices=list(ordered(f))
  ac=tabs[i+2][1:];br=tabs[i+3][1:]
  stats['AC']+=len(ac);stats['BR']+=len(br)
  assert [r[-1] for r in ac if r[-1]]==[q['id'] for q in choices]
  assert [r[-1] for r in br if r[-1] and r[-1]!='VH']==[q['id'] for q in choices]
  for q in choices:
   src=q['id']
   rule=next(r[1] for r in br if r[-1]==src)
   criterion=next(r[2] for r in ac if r[-1]==src)
   assert decision(q) in rule
   assert all(w in criterion for w in ('Given','When','Then'))
   if 'package' in q:
    assert decision(q)+' lượt' in criterion
    assert next(r for t in tabs for r in t if r[0]==q['package'])[-1]==decision(q)
   stats['mapped']+=1
  stats['duplicates']+=len(ac)-len(set(r[2] for r in ac))
  if f['key']==8 and 'Birthday' in path.name:assert '14 ngày' not in tabs[i][-1][1]
  if 'Change' in path.name and f['key']==8:assert 'Số ngày cần đạt — 14' in str(br) and 'Số ngày cần đạt — 7' not in str(br)
 assert len(doc.inline_shapes)==sum(len(s['pics']) for s in d['screens'] if not s.get('skip'))
 return dict(stats)
out={}
for p in sorted((root/'documents').glob('*-project.zip')):
 out[p.name]=inspect(p)
 print(p.name,out[p.name],flush=True)
(root/'test-results/traceability.json').write_text(json.dumps(out,indent=2))
assert len(out)==30
print('TOTAL',sum((collections.Counter(x) for x in out.values()),collections.Counter()))
