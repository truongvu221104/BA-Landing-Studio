from app import *
import sys,shutil
from playwright.sync_api import sync_playwright
from unittest.mock import patch
base=Path(sys.argv[1]);Path('data/samples').mkdir(exist_ok=True)
for code,pat in [('T031','01-Phi*'),('T028','05-T028*'),('T037','03-T037*3-3*')]:
 p=next(base.glob(pat))
 d=analyze(p.read_bytes(),p.name)
 assert d['issues'] and len(d['sheets'])==(10 if code=='T031' else 4)
 if code=='T031':
  order=p
  assert len(d['tables'][1]['rows'])==20
  assert sum('US_007' in x['question'] for x in d['issues'])==2
  assert set([1,2,4,8,10,9,13,25])<=set(f['key'] for f in d['features'])
  assert not any('100%' in x['question'] for x in d['issues'])
 else:assert d['meta']['Loại']['value']=='Landing VIP'
 print(code,len(d['sheets']),'sheets',len(d['features']),'candidates',len(d['issues']),'questions')
 Path('data/samples/'+code+'.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
 try:word(d,True);raise AssertionError()
 except ValueError:pass
 for f in d['features']:
  x=next((x for x in library if x['key']==f['key']),None)
  if x and code=='T031':
   f.update(reference=x['source'],actor=x['actor'],goal=x['goal'],benefit=x['benefit'],ac='\n'.join(' | '.join(a).replace('\n',' ') for a in x['ac']),rules='\n'.join(x['rules']),status='INHERITED')
 for f in d['features']:
  if not f['ac']:f['ac']='Chờ BA xác định | Chưa có mẫu được chọn'
 b=word(d);assert Document(io.BytesIO(b)).tables
 Path('data/samples/'+code+'.docx').write_bytes(b)
print('PASS 3 JSON, draft Word, final blocked')
with patch.dict(os.environ,OPENAI_API_KEY='mock'),patch('urllib.request.urlopen',return_value=io.StringIO(json.dumps({'choices':[{'message':{'content':json.dumps({'features':[dict(source='S1!1',name='Test',rules='a',ac='b')]})}}]}))):
 assert ai(d)['features'][-1]['name']=='Test'
print('PASS AI mock')
server=ThreadingHTTPServer(('127.0.0.1',8765),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
import urllib.request as http
url="http://127.0.0.1:8765"
assert b"BA Studio" in http.urlopen(url).read()
headers={"Origin":url,"File":"T031.xlsx"}
response=http.urlopen(http.Request(url+"/parse",order.read_bytes(),headers)).read()
assert json.loads(response)["features"]
assert Document(io.BytesIO(http.urlopen(http.Request(url+"/draft",response,headers)).read())).tables
print("PASS HTTP import and DOCX")
if "--browser" not in sys.argv:sys.exit()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'))
 page=b.new_page();page.on('pageerror',lambda e:print('ERROR',e))
 page.on('dialog',lambda dlg:dlg.accept())
 page.goto('http://127.0.0.1:8765')
 page.wait_for_selector('#empty')
 page.locator('input[type=file]').set_input_files(order)
 page.wait_for_selector('nav')
 page.locator('nav button').nth(1).click()
 page.locator('article button').first.click()
 page.wait_for_selector('details[open]')
 page.reload();page.wait_for_selector('nav')
 assert page.evaluate("d.features.some(x=>x.status=='INHERITED')")
 page.locator('nav button').nth(6).click()
 with page.expect_download() as dl:page.get_by_text('Word nháp').click()
 assert Document(dl.value.path()).tables
 print('PASS Chromium import, reuse, reload, DOCX download')
 b.close()
