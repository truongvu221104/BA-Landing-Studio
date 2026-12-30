from app import *
from PIL import Image
from playwright.sync_api import sync_playwright
import zipfile
art=Path(os.environ['QA_ART'])
with ThreadingHTTPServer(('127.0.0.1',int(os.environ['QA_PORT'])),Handler) as server,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 b=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'))
 c=b.new_context(viewport=dict(width=1366,height=768));p=c.new_page()
 c.tracing.start(screenshots=True,snapshots=True)
 p.set_default_timeout(6000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('dialog',lambda dlg:dlg.accept('Thử nghiệm') if dlg.type=='prompt' else dlg.accept())
 def click(t):p.get_by_role('button',name=t,exact=True).click()
 def count(n):p.wait_for_function(f'd.screens[0].pics.length==={n}')
 def draw(x,y,u,v):
  p.wait_for_function('document.querySelector("#plan")?.style.width')
  canvas=p.locator('#plan');canvas.evaluate("c=>c.parentElement.scrollIntoView({block:'center'})")
  rect=canvas.bounding_box()
  p.mouse.move(rect['x']+rect['width']*x,rect['y']+rect['height']*y);p.mouse.down()
  p.mouse.move(rect['x']+rect['width']*u,rect['y']+rect['height']*v);p.mouse.up()
 try:
  p.goto('http://127.0.0.1:'+os.environ['QA_PORT']);click('Thử với mẫu T031')
  p.locator('nav button').nth(4).click();click('＋ Thêm giao diện')
  paths=[]
  for ext,size in zip(['png','jpg','jpeg','webp'],[(120,3800),(3600,2200),(650,340),(600,300)]):
   path='thiết kế.'+ext
   Image.new('RGBA' if ext=='png' else 'RGB',size,'#28a7cc88').save(path)
   paths.append(path)
  picker=p.locator('#drop input[type=file]').first
  picker.set_input_files(paths);count(4)
  p.locator('#drop select').select_option(label='Mobile Web')
  p.locator('#drop input[list]').fill('Hết lượt QA')
  click('＋ Thêm dòng');click('+');draw(.05,.05,.25,.25)
  click('Di chuyển');draw(.1,.1,.2,.2)
  box=p.evaluate('Object.values(d.screens[0].rows[0].boxes)[0]')
  assert max(abs(a-b) for a,b in zip(box,[150,150,350,350]))<12,box
  click('−');click('Cắt bản sao');draw(.1,.1,.4,.4);count(5)
  click('←');click('→');click('Xóa ảnh');count(4)
  p.evaluate("""async()=>{const blob=await(await fetch('/asset/'+d.screens[0].pics[3].hash)).blob()
   const t=new DataTransfer();t.items.add(new File([blob],'dup.png',{type:'image/png'}))
   document.querySelector('#drop').dispatchEvent(new DragEvent('drop',{dataTransfer:t}))}""")
  count(5)
  p.evaluate("""async()=>{const blob=await(await fetch('/asset/'+d.screens[0].pics[3].hash)).blob()
   const t=new DataTransfer();t.items.add(new File([blob],'paste.png',{type:'image/png'}))
   document.dispatchEvent(new ClipboardEvent('paste',{clipboardData:t}))}""")
  count(6)
  for payload in [b'bad',b'x'*16000001]:
   with p.expect_response(lambda r:r.url.endswith('/photo') and r.status==400):
    picker.set_input_files(dict(name='bad.png',mimeType='image/png',buffer=payload))
   count(6)
  click('Lưu mẫu');click('Sao chép');click('Xóa')
  before=p.evaluate('d.screens')
  assert before[0]['pics'][3]['state']=='Hết lượt QA'
  p.reload();p.wait_for_selector('nav')
  assert p.evaluate('d.screens')==before
  p.locator('nav button').nth(4).click()
  for width in [1920,1536,1366,1280,820,390]:
   p.set_viewport_size(dict(width=width,height=800))
   print('width',width,'overflow',p.evaluate('document.documentElement.scrollWidth-innerWidth'))
   p.screenshot(path=art/'screenshots'/f'images-{width}.png')
  assert not errors,errors
  print('PASS formats, move, zoom, crop, drop, synthetic paste, reload')
 except Exception:
  c.tracing.stop(path=art/'traces'/'images.zip');raise
 finally:
  b.close();server.shutdown()
