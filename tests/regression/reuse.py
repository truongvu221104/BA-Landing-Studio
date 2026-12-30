from app import *
import subprocess
from pathlib import Path
birth=analyze(Path('tests/fixtures/Sinh nhật.xlsx').read_bytes(),'birthday.xlsx')
def sample(n):return json.loads(Path('data/samples/'+n+'.json').read_bytes())
def get(p,k):return next(f for f in p['features'] if f['key']==k)
pairs=[]
for a,b,k in [('T028','T037',18),('T037','T028',18),('T031','Birthday',8),('Birthday','T031',8),('Server','NewServer',16),('Birthday','Custom',24)]:
 sources={'Birthday':birth,'Server':server_sample()}
 source=deepcopy(get(sources[a] if a in sources else sample(a),k))
 target=get(birth if b=='Birthday' else prepare(dict(features=[feature(k,names[k-1],'QA','QA','New')],tables=[],issues=[])) if b in ('NewServer','Custom') else sample(b),k)
 source.update(status='CONFIRMED',rules='Game QA cũ 4.250 OnG https://example.test',ac='QA | 01/01/2025',ui='Server QA cũ',benefit='Quà cũ',goal='Nhân vật cũ')
 pairs.append([a,b,source,target])
Path('pairs.json').write_text(json.dumps(pairs),'utf8')
subprocess.run(['node','tests/reuse.js'],check=True)
