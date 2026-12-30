from app import *
import time,psutil,uuid
from PIL import Image
from pathlib import Path
def measure(fn,*args):
 start=time.perf_counter();res=fn(*args)
 return res,round((time.perf_counter()-start)*1000,2)
src=Path(os.environ['BA_DATA'])
if src.exists():
 for p in src.glob('*.xlsx'):
  raw=p.read_bytes()
  print(p.name[:8], 'parse_ms',measure(parse,raw)[1],'analyze_including_parse_ms',measure(analyze,raw,p.name)[1])
print('rank_ms',measure(rank,'Điểm danh 14 ngày')[1])
hashes=[]
for color in ['red','blue','green']:
 buf=io.BytesIO();Image.new('RGBA',(800,400),color).save(buf,'PNG')
 h,ms=measure(studio.upload,buf.getvalue());hashes.append(h);print('photo_ms',ms)
rows=[]
for n,m in [(30,10),(50,30),(100,50)]:
 d=server_sample();base=d['features']
 d['features']=[dict(deepcopy(base[i%7]),uid=str(i)) for i in range(n)]
 d['screens']=[dict(name='QA '+str(i),kind='Page',links=[str(i)],pics=[dict(id=str(j),platform='PC',state='QA',hash=h,history=hashes[:1]) for j,h in enumerate(hashes[1:])],rows=[dict(cells=['QA','','','','','','Hiển thị'],boxes={})],note='',diff='',questions=[],wide=True) for i in range(m)]
 z,pack=measure(studio.pack,d);restored,unpack=measure(studio.unpack,z)
 assert restored==d
 b,export=measure(word,d)
 assert len(Document(io.BytesIO(b)).inline_shapes)==2*m
 rows.append([n,m,pack,unpack,export,len(z),len(b),round(psutil.Process().memory_info().rss/1048576,1)])
 print(rows[-1],flush=True)
Path(os.environ['QA_ART'],'test-results','performance.json').write_text(json.dumps(rows))
