from app import *
import subprocess
from unittest.mock import patch
from jsonschema import validate
example=server_sample()
validate(example,json.loads(Path('data/schema.json').read_text()))
assert len(example['features'])==7 and sum(len(f['ui'].splitlines()) for f in example['features'])==54
assert Document(io.BytesIO(word(example))).tables
print('PASS T037 Server 7 US, 54 UI rows and Word draft')
d=json.loads(Path('data/samples/T031.json').read_text('utf8'))
for f in d['features']:
 for k in ['fields','uid']:f.pop(k,None)
prepare(d)
validate(d,json.loads(Path('data/schema.json').read_text()))
f=next(f for f in d['features'] if f['key']==13)
assert len([q for q in f['fields'] if q['state']=='conflict'])==2
f['status']='CONFIRMED'
data=dict(key=13,source='S1!1',name='Nạp',rules='abc',ac='xyz',question='Hỏi VH')
before=deepcopy(f)
with patch.dict(os.environ,OPENAI_API_KEY='mock'),patch('urllib.request.urlopen',return_value=io.StringIO(json.dumps({'choices':[{'message':{'content':json.dumps({'features':[data]})}}]}))):
 ai(d)
assert f==before
print('PASS legacy import and protected AI decision')
with ThreadingHTTPServer(('127.0.0.1',8765),Handler) as server:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 subprocess.run(['node','tests/legacy/workflow.js'],check=True)
 server.shutdown()
