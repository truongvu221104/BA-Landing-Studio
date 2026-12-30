"""Run in isolation from run_qa.py. Pass --soak to continue browsing for one hour."""
from app import *
def meta_edit(p,text):
 p.locator('[data-key="Tên"]').click()
 p.locator('dialog input[name=v]').fill(text)
 p.locator('dialog button.on').click()
import psutil,time,statistics,sys,zipfile
from PIL import Image
from playwright.sync_api import sync_playwright
from collections import defaultdict,Counter
art=Path(os.environ['QA_ART'])
duration=3600 if '--soak' in sys.argv else 0
tag='soak' if duration else 'stability'
proc=psutil.Process()
t0=time.perf_counter()
stats=defaultdict(list)
calls=Counter()
errors=[]
samples=[]
def sample():
 processes=[proc]+proc.children(recursive=True)
 cpu=rss=0
 for q in processes:
  try:cpu+=sum(q.cpu_times()[:2]);rss+=q.memory_info().rss
  except psutil.Error:pass
 samples.append([round(time.perf_counter()-t0,2),round(cpu,2),round(rss/1048576,1)])
def measure(k,fn):
 t=time.perf_counter()
 result=fn()
 stats[k].append(round((time.perf_counter()-t)*1000,2))
 return result
def dump():
 result={}
 for k,v in stats.items():
  result[k]=[len(v),v[0],min(v),round(statistics.mean(v),2),statistics.median(v),sorted(v)[(len(v)*95+99)//100-1],max(v)]
 obj=dict(elapsed=time.perf_counter()-t0,times=result,resources=samples,calls=calls,errors=errors)
 (art/'performance'/(tag+'.json')).write_text(json.dumps(obj,ensure_ascii=False),'utf8')
def response(r):
 key=r.url.split('/')[-1]
 if r.request.method=='POST':calls[key]+=1
 if r.status>=400:errors.append([key,r.status])
url='http://127.0.0.1:'+os.environ['QA_PORT']
with ThreadingHTTPServer(('127.0.0.1',int(os.environ['QA_PORT'])),Handler) as server,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 b=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'))
 c=b.new_context();p=c.new_page();p.set_default_timeout(15000)
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('response',response)
 p.on('dialog',lambda d:d.accept('QA') if d.type=='prompt' else d.accept())
 try:
  p.goto(url);p.wait_for_selector('#empty')
  def load(path):
   p.locator('header input').set_input_files(path)
   p.wait_for_function("document.querySelector('nav .on')?.textContent.includes('Order') && !document.querySelector('header input').value")
  def nav(i):p.locator('nav button').nth(i).click()
  def btn(t):p.get_by_role('button',name=t,exact=True).click()
  def save(label,path):
   with p.expect_download() as dl:btn(label)
   dl.value.save_as(path)
  path=Path('tests/fixtures/Sinh nhật.xlsx')
  load(path)
  t0=time.perf_counter();sample()
  if duration:
   n=0
   while time.perf_counter()-t0<duration:
    measure('tab',lambda:nav(n%7))
    if n%7==0:
     meta_edit(p,'Thử độ bền '+str(n))
     assert p.evaluate("JSON.parse(localStorage.order).meta['Tên'].value")=='Thử độ bền '+str(n)
    if n%7==6:
     save('Lưu ZIP kèm ảnh','soak.zip')
     assert zipfile.ZipFile('soak.zip').testzip() is None
    n+=1
    if n%6==1:sample();dump()
    p.wait_for_timeout(5000)
  else:
   for i in range(20):
    nav(2);measure('import',lambda:load(path))
   sample()
   for i in range(200):
    measure('tab',lambda:nav(i%7))
    if i%20==0:sample()
   for i in range(30):
    nav(0)
    measure('input',lambda:meta_edit(p,'Độ bền '+str(i)))
    measure('form',lambda:nav(2))
   for i in range(200):
    measure('edit',lambda:p.locator('.question .pills input').first.click())
    if i%20==0:sample()
   nav(6)
   for i in range(30):
    measure('save',lambda:save('Lưu ZIP kèm ảnh','project.zip'))
    before=p.evaluate('d')
    measure('open',lambda:load('project.zip'))
    assert before==p.evaluate('d')
    nav(6)
   sample()
   nav(4);btn('＋ Thêm giao diện')
   for i in range(30):
    Image.new('RGB',(720,480),(i,40,90)).save('pic.png')
    def photo():
     p.locator('#drop input[type=file]').last.set_input_files('pic.png')
     p.wait_for_function("n=>d.screens[0].pics[0]?.history.length===n && document.querySelector('#plan')?.style.width",arg=i)
    measure('photo',photo)
   sample()
   nav(2)
   p.evaluate("""()=>{for(let i=0;i<document.querySelectorAll('.question').length;i++)document.querySelectorAll('.question')[i].querySelector('.pills input').click()}""")
   for i in range(20):
    def generate_once():
     btn('Xem thay đổi và duyệt');p.locator('#preview button').click()
    measure('generate',generate_once)
   nav(6)
   for i in range(10):
    measure('docx',lambda:save('Word nháp','draft.docx'))
    assert Document('draft.docx').tables
   assert calls['photo']==30 and calls['generate']==20 and calls['draft']==10 and calls['pack']==30 and calls['unpack']==30
  assert not errors,errors
 finally:
  sample();dump();b.close();server.shutdown()
