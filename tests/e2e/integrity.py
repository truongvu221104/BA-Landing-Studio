from app import *
from playwright.sync_api import sync_playwright
art=Path(os.environ['QA_ART'])
port=int(os.environ['QA_PORT'])
with ThreadingHTTPServer(('127.0.0.1',port),Handler) as server,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 b=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'))
 c=b.new_context();p=c.new_page();p.set_default_timeout(6000)
 c.tracing.start(screenshots=True,snapshots=True)
 errors=[]
 p.on('dialog',lambda dlg:dlg.accept());p.on('pageerror',lambda err:errors.append(str(err)))
 def upload(x):
  p.locator('header input').set_input_files(dict(name='d.json',mimeType='application/json',buffer=json.dumps(x).encode()))
 try:
  p.goto('http://127.0.0.1:'+str(port));p.get_by_text('Thử với mẫu T031').click();p.wait_for_selector('nav')
  previous=p.evaluate('d')
  damaged=dict(previous,features=[{'name':'QA','fields':'invalid'}])
  upload(damaged);p.wait_for_function("!document.querySelector('header input').value")
  assert p.evaluate('d')==previous
  p.route('**/pack',lambda r:r.abort())
  p.locator('nav button').last.click()
  p.get_by_text('Lưu ZIP kèm ảnh').click()
  p.wait_for_function('msg.textContent && !msg.textContent.includes("Đang")')
  assert p.evaluate('JSON.parse(localStorage.order)')==previous
  p.unroute('**/pack')
  upload(dict(schema='1.0',features=[dict(name='QA')],meta={'Tên':dict(value='QA',source='QA')}))
  p.wait_for_function("d.meta['Tên'].value==='QA'")
  assert p.evaluate('d.features[0].fields.length')>0
  p.get_by_text('Đổi sang bản trước').click()
  p.wait_for_function("d.meta['Tên'].value!=='QA'")
  assert p.evaluate('d')==previous
  assert not errors,errors
  print('PASS invalid nested fields, failed save, legacy optional fields, restore')
 except Exception:
  c.tracing.stop(path=art/'traces'/'integrity-failure.zip');raise
 finally:b.close();server.shutdown()
