from app import *
from unittest.mock import patch
from urllib.error import HTTPError
from PIL import Image
from http.client import IncompleteRead
os.environ['OPENAI_API_KEY']='mock'
d=json.loads(Path('data/samples/T031.json').read_bytes())
f=d['features'][0];f['status']='CONFIRMED'
initial=deepcopy(d)
def reply(content):
 return io.StringIO(json.dumps(dict(choices=[dict(message=dict(content=content))],usage=dict(prompt_tokens=100,completion_tokens=20,total_tokens=120))))
for err in [TimeoutError(),ConnectionError(),IncompleteRead(b''),*[HTTPError('',n,'',{},None) for n in [400,401,429,500]]]:
 with patch('urllib.request.urlopen',side_effect=err):
  try:ai(d)
  except type(err):pass
  else:raise AssertionError()
  assert d==initial
for response in ['','{}','{"features":"abc"}','[]','{']:
 with patch('urllib.request.urlopen',return_value=reply(response)):
  try:ai(d)
  except ValueError:pass
  else:raise AssertionError()
  assert d==initial
item=dict(key=0,source='S1!1',name='QA',rules='A',ac='B')
with patch('urllib.request.urlopen',return_value=reply(json.dumps(dict(features=[item,item,dict(item,key=999,name='Bad'),dict(item,source='S99!1',name='Bad'),dict(item,key=f['key'],question='Thay?')])))) as call:
 ai(d)
 assert len(d['features'])==len(initial['features'])+1 and f==initial['features'][0]
 assert 'S1!1' in json.loads(call.call_args.args[0].data)['messages'][1]['content']
os.environ.update(BA_INPUT_USD='1',BA_OUTPUT_USD='2')
b=io.BytesIO();Image.new('RGB',(400,400)).save(b,'PNG')
x=dict(images=[dict(id='a',hash=studio.upload(b.getvalue()))],target=dict(boxes={'a':[100,100,300,300]}),context=['VH'])
def mock(cells,opts=[]):
 return reply(json.dumps(dict(rows=[dict(cells=cells,boxes={'a':'1234'})],questions=[dict(text='Xác nhận?',options=opts)])))
for bad in [mock('1234567'),mock(['A']*7,[None])]:
 with patch('urllib.request.urlopen',return_value=bad):
  try:vision.analyze(x)
  except ValueError:continue
  raise AssertionError()
with patch('urllib.request.urlopen',return_value=mock(['A']*7)) as call:
 out=vision.analyze(x)
 assert not out['rows'][0]['boxes'] and out['cost']==.00014
 uri=json.loads(call.call_args.args[0].data)['messages'][0]['content'][-1]['image_url']['url']
 assert Image.open(io.BytesIO(vision.base64.b64decode(uri.split(',')[1]))).size==(110,110)
 assert vision.analyze(x)['cached'] and call.call_count==1
 for k,v in [('note','a'),('context',['VH2']),('images',[])]:assert not vision.estimate(dict(x,**{k:v}))['cached']
 with patch.object(vision,'PROMPT','new'):assert not vision.estimate(x)['cached']
 with patch.dict(os.environ,BA_VISION_MODEL='new'):assert not vision.estimate(x)['cached']
print('PASS mock HTTP, JSON, merge, crop, cache, cost')
