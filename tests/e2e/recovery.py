from app import *
def meta_edit(p,text):
 p.locator('[data-key="Tên"]').click()
 p.locator('dialog input[name=v]').fill(text)
 p.locator('dialog button.on').click()
from playwright.sync_api import sync_playwright
import zipfile
art=Path(os.environ['QA_ART'])
url='http://127.0.0.1:'+os.environ['QA_PORT']
with ThreadingHTTPServer(('127.0.0.1',int(os.environ['QA_PORT'])),Handler) as server,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 b=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'))
 c=b.new_context();c.tracing.start(screenshots=True,snapshots=True)
 def page():
  p=c.new_page();p.set_default_timeout(6000)
  p.on('dialog',lambda d:d.accept());p.goto(url);return p
 try:
  p=page();p.get_by_text('Thử với mẫu T031').click()
  p.locator('nav button').first.click()
  q=page();q.wait_for_selector('nav')
  meta_edit(p,'QA A')
  meta_edit(q,'QA B')
  q.wait_for_selector('#storageWarning')
  assert q.evaluate("JSON.parse(localStorage.order).meta['Tên'].value")=='QA A'
  assert q.evaluate("d.meta['Tên'].value")=='QA B'
  q.reload();q.wait_for_selector('nav')
  q.evaluate("""()=>{try{for(let i=0;i<200;i++)localStorage['fill'+i]='x'.repeat(100000)}catch{}
    try{for(let i=0;i<110;i++)localStorage['pad'+i]='x'.repeat(1000)}catch{}}""")
  meta_edit(q,'Q'*2000)
  q.wait_for_selector('#storageWarning')
  q.evaluate("()=>{for(const key of Object.keys(localStorage))if(/^(pad|fill)/.test(key))localStorage.removeItem(key)}")
  q.close()
  p.locator('nav button').nth(4).click();p.get_by_text('Đề xuất từ US').click()
  from PIL import Image
  buf=io.BytesIO();Image.new('RGB',(400,300)).save(buf,'PNG')
  p.locator('#drop input[type=file]').first.set_input_files(dict(name='ảnh.png',mimeType='image/png',buffer=buf.getvalue()))
  p.wait_for_selector('#plan')
  p.evaluate("""()=>{const f=d.features[0];f.vh='Quyết định VH';Object.assign(f.fields[0],{value:'Khác',other:'Kênh QA',state:'vh'})}""")
  bodies=[]
  def fake(route):
   bodies.append(route.request.post_data_json)
   route.fulfill(json=dict(rows=[dict(cells=['Nút','Button','','','','',str(i)],boxes={}) for i in [1,2]],diff='',questions=[],tokens=20,model='mock'))
  p.route('**/vision',fake)
  p.evaluate("localStorage['ba.ai.v1']=JSON.stringify({config:{...AICore.defaults,provider:'api',api:true},history:[],notes:{}})")
  p.get_by_text('Phân tích AI · PC / Mobile').click()
  p.get_by_text('Áp dụng lựa chọn').click()
  assert 'Kênh QA' in str(bodies[0]) and 'Quyết định VH' in str(bodies[0])
  assert p.evaluate('d.screens[0].rows.length')==2
  before=p.evaluate('d')
  z=io.BytesIO()
  with zipfile.ZipFile(z,'w') as out:out.writestr('project.json',json.dumps(before))
  with p.expect_response(lambda r:r.url.endswith('/unpack') and r.status==400):
   p.locator('header input').set_input_files(dict(name='missing.zip',mimeType='application/zip',buffer=z.getvalue()))
  assert p.evaluate('d')==before
  print('PASS concurrent tabs, quota, custom context, duplicate labels, missing image')
 except Exception:
  c.tracing.stop(path=art/'traces'/'recovery.zip');raise
 finally:
  b.close();server.shutdown()
