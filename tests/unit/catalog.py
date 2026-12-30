from backend import configuration as cfg
from app import *
for k,name in enumerate(names,1):
 f=dict(name=name,key=k,fields=cfg.fields(k),vh='QA giả lập')
 for q in f['fields']:
  q.update(state='vh',value='1' if q['type']=='number' else [q['options'][0]] if q['type']=='multi' else q['options'][0])
 out=generate(f)
 assert all(a in out['ac'] for a in ['Given','When','Then'])
 assert all(cfg.answer(q) in out['rules'] for q in active(f))
 assert len({q['id'] for q in f['fields']})==len(f['fields'])
 print(k,name,[g for g in cfg.GROUPS if not any(q['group']==g for q in f['fields'])])
d=server_sample()
assert [len(d['features'])]+[sum(len(f[k].splitlines()) for f in d['features']) for k in ('ac','rules','ui')]==[7,59,48,54]
assert 'Trong ngày đạt điều kiện' in str(d['features'][-1])
assert rank(library[0]['source']+' '+library[0]['goal'])[0]==library[0]['source']
assert rank('ΩΩΩΩ')==[]
print('PASS 30 cấu hình, T037, xếp hạng')
