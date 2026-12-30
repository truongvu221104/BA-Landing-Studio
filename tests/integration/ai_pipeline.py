from app import *
from unittest.mock import patch
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
d=json.loads(Path('data/samples/T031.json').read_bytes())
for fn,arg in [(ai,d),(vision.analyze,dict(images=[],task='no-key'))]:
 with patch.dict(os.environ,OPENAI_API_KEY=''):
  try:fn(arg)
  except ValueError as e:assert 'OPENAI_API_KEY' in str(e)
  else:raise AssertionError()
def response():
 return io.StringIO(json.dumps(dict(choices=[dict(message=dict(content='{"features":[]}'))],usage=dict(prompt_tokens=10,completion_tokens=2,total_tokens=12))))
with patch.dict(os.environ,OPENAI_API_KEY='mock'),patch('urllib.request.urlopen',side_effect=[HTTPError('',429,'',{},None),response()]) as call:
 with ThreadPoolExecutor(4) as pool:results=list(pool.map(ai,[deepcopy(d) for _ in range(4)]))
 assert call.call_count==2 and sum(bool(x['aiUsage']['cached']) for x in results)==3
 assert all(x['aiUsage']['input']==10 for x in results)
with patch.dict(os.environ,OPENAI_API_KEY='mock',BA_MODEL='QA2'),patch('urllib.request.urlopen',return_value=response()) as call:
 ai(deepcopy(d));assert call.call_count==1
print('PASS retry, model, concurrent cache, no key, usage')
