from app import *
from playwright.sync_api import sync_playwright
from PIL import Image
import time,zipfile,traceback,subprocess,shutil
art=Path(os.environ['QA_ART']);data=Path(os.environ['BA_DATA'])
url='http://127.0.0.1:'+os.environ['QA_PORT']
port=int(os.environ['QA_PORT'])
failed=[]
def start():
 server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 return server
server=start()
def photo(path):
 with zipfile.ZipFile(path) as z:
  for f in z.namelist():
   if '/media/' in f and f.lower().endswith(('.png','.jpeg','.jpg')):
    im=Image.open(io.BytesIO(z.read(f)))
    if im.width>300 and im.height>150:
     im.thumbnail((700,500));im.save('ảnh.png');return
 raise AssertionError()
def shot(s):
 p.screenshot(path=art/'screenshots'/f'{width}-{code}-{s}.png')
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),s
def nav(n):p.locator('nav button').nth(n).click()
def btn(t):return p.get_by_role('button',name=t,exact=True)
def save(t,name):
 with p.expect_download() as dl:btn(t).click()
 dest=art/'documents'/f'{width}-{name}';dl.value.save_as(dest)
 if name.endswith('.docx'):
  doc=Document(dest)
  assert doc.tables and doc.paragraphs[0].text==p.evaluate("d.meta['Tên'].value")
  return doc
def load(f):
 p.locator('header input').set_input_files(f)
 p.wait_for_selector('nav')
def configure(idx,days):
 p.locator('aside button').nth(idx+1).click()
 p.evaluate("""days=>{
 for(let n=0;n<document.querySelectorAll('.question').length;n++){
 const s=document.querySelectorAll('.question')[n],label=s.querySelector('b').textContent
 const num=s.querySelector('input[type=number]')
 if(num){num.value=label.includes('Thời hạn')?(num.value||14):label.includes('ngày')?days:(num.value||'1');num.dispatchEvent(new Event('input'));continue}
 const options=[...s.querySelectorAll('.pills input')]
 if(options.length){
 const o=options.find(x=>x.value===(label==='Cách tính giao dịch'&&document.querySelector('.panel h3').textContent==='Nạp tích lũy'?'Nạp tích lũy':label==='Cách nhận thưởng'&&days===14?'Người chơi bấm nhận':''))||options.find(x=>x.checked)||options[0]
 if(!o.checked)o.click()
 }
 }
 }""",days)
 if idx==0 or no==5:
  section=p.locator('section.question').filter(has_text='Khi không đủ điều kiện').first
  section.locator('input[value="Khác"]').check()
  section.locator('textarea').fill('Kiểm tra lại điều kiện • VH giả lập')
  section.get_by_role('button',name='VH đã chốt').click()
 p.locator('.panel article textarea').last.fill('VH giả lập QA • không dùng phát hành')
 btn('Xem thay đổi và duyệt').click()
 p.locator('#preview button').click()
 assert p.evaluate("d.features[selected].status==='CONFIRMED'")
with sync_playwright() as pw:
 for width,height in [(1366,768),(1440,900),(1536,864),(1920,1080),(1280,720)]:
  if os.getenv('QA_WIDTH') and str(width)!=os.environ['QA_WIDTH']:continue
  studio.ROOT=Path(f'.studio-{width}')
  for no,code in enumerate(['T031','T028','T037','Server','Birthday','Change']):
   browser=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'))
   c=browser.new_context(viewport=dict(width=width,height=height));c.tracing.start(screenshots=True,snapshots=True)
   p=c.new_page();p.set_default_timeout(10000);errors=[];calls=[]
   p.on('console',lambda m:errors.append(m.text[:200]) if m.type=='error' else None)
   p.on('pageerror',lambda e:errors.append(str(e)))
   p.on('response',lambda r:calls.append((r.status,r.url.split('/')[-1])))
   p.on('dialog',lambda dlg:dlg.accept('Popup QA') if dlg.type=='prompt' else dlg.accept())
   try:
    p.goto(url);p.wait_for_selector('#empty')
    t=time.perf_counter()
    if no<3:
     order=next(data.glob('*'+code+'*.xlsx'));load(order)
     expected=['Ta Là Hắc Ngộ Không - Landing Sự kiện','Đế Vương Vinh Quy','HÀO QUANG TAM QUỐC'][no]
     assert p.evaluate("d.meta['Tên'].value")==expected
     assert p.evaluate('d.tables[0].rows.length')==[3,5,6][no]
     if no==0:assert p.evaluate("d.issues.filter(x=>x.question.includes('US_007')).length")==2
    elif no==3:
     btn('T037 · Server mới').click();p.wait_for_selector('nav')
     assert p.evaluate('d.features.length')==7
    elif no==4:load(Path('tests/fixtures/Sinh nhật.xlsx'))
    else:
     load(art/'documents'/f'{width}-Birthday.zip')
     assert p.evaluate('d')==before
     assert p.evaluate('d.screens[0].rows[0].lock && d.screens[0].stamp')
    print('METRIC',code,'open',time.perf_counter()-t,flush=True)
    shot('order')
    nav(0)
    if no==3:
     for label,date in [('Bắt đầu','01/12/2026'),('Kết thúc','14/12/2026')]:
      p.locator('[data-key="'+label+'"]').click()
      p.locator('dialog input[name=v]').fill(date)
      p.locator('dialog button.on').click()
    if no==4:
     p.locator('[data-key="Kết thúc"]').click()
     p.locator('dialog input[name=v]').fill('30/01/2027')
     p.locator('dialog button.on').click()
    t=time.perf_counter();nav(1);print('METRIC',code,'tab',time.perf_counter()-t)
    nav(3)
    for el in p.locator('article input:not([type])').all():
     label=el.locator('..').inner_text()
     if 'Nguồn' in label:el.fill('QA giả lập')
     elif 'Quyết định' in label:el.fill('QA giả lập')
    p.evaluate("""()=>{for(const a of document.querySelectorAll('article')){
     if(!a.querySelector('.pills'))continue
     const q=a.querySelector('b')?.textContent||''
     const input=a.querySelector('label input:not([type=radio])')
     if(input){input.value=q.includes('Bắt đầu')?'01/12/2026':q.includes('Kết thúc')?'31/01/2027':q.includes('Nền tảng')?'Web PC':'VH giả lập QA';input.dispatchEvent(new Event('input'))}
    }}""")
    shot('vh')
    nav(2);keys=p.evaluate('d.features.map(f=>f.key)')
    if no==5:
     configure(keys.index(8),14)
     p.locator('aside button').nth(keys.index(11)+1).click();btn('Loại khỏi phạm vi').click()
    else:
     for idx in range(len(keys)):configure(idx,7)
    shot('config');nav(5);shot('review')
    nav(4)
    if no==5:
     btn('＋ Thêm giao diện').click()
     p.locator('#studio select').last.select_option(label='Popup')
     btn('Không áp dụng').click()
     p.locator('#screenList button').first.click()
     Image.new('RGB',(600,400),'teal').save('v2.png')
     p.locator('#drop input[type=file]').last.set_input_files('v2.png')
     btn('Đã kiểm tra').click()
    else:
     btn('＋ Thêm giao diện').click()
     p.locator('#studio details summary').click()
     p.locator('#studio details input').first.check()
     if no==0:photo(order)
     elif no==3:photo(next(data.glob('T037*.docm')))
     else:Image.new('RGB',(600,400),'navy').save('ảnh.png')
     t=time.perf_counter();p.locator('#drop input[type=file]').first.set_input_files('ảnh.png')
     p.wait_for_function('document.querySelector("#plan")?.style.width')
     print('METRIC',code,'upload-display',time.perf_counter()-t)
     btn('＋ Thêm dòng').click()
     p.locator('#line0 input').first.fill('Nút QA')
     p.locator('#line0 textarea').fill('Dòng thử nghiệm\nĐã kiểm tra & <QA>')
     canvas=p.locator('#plan');canvas.evaluate("c=>{c.parentElement.scrollIntoView({block:'center'});c.parentElement.scrollTop=0}")
     p.wait_for_function('document.querySelector("#plan")?.style.width')
     b=canvas.bounding_box()
     scale=min(1,550/b['height'])
     for x,y in [(.1,.1*scale),(.4,.4*scale)]:
      p.mouse.move(b['x']+b['width']*x,b['y']+b['height']*y)
      if x==.1:p.mouse.down()
      else:p.mouse.up()
     box=p.evaluate('Object.values(d.screens[0].rows[0].boxes)[0]')
     assert box and max(abs(v-t) for v,t in zip(box,[100,100*scale,400,400*scale]))<12,box
     btn('Khóa').click()
     if no==1:btn('Word 8 cột').click()
    btn('Duyệt giao diện').click();p.wait_for_function('!!d.screens[0].stamp')
    p.locator('#plan').scroll_into_view_if_needed();shot('canvas')
    nav(6);p.locator('article input').first.fill('QA giả lập')
    shot('export')
    save('Lưu ZIP kèm ảnh',code+'-project.zip')
    saved=p.evaluate('d')
    p.reload();p.wait_for_selector('nav')
    assert saved==p.evaluate('d')
    nav(2)
    p.locator('header input').set_input_files(art/'documents'/f'{width}-{code}-project.zip')
    p.wait_for_function("document.querySelector('nav .on')?.textContent.includes('Order') && !document.querySelector('header input').value")
    assert saved==p.evaluate('d')
    nav(6)
    draft=save('Word nháp',code+'-draft.docx')
    assert len(draft.inline_shapes)==1
    btn('Kiểm tra trước khi xuất').click()
    p.wait_for_function("msg.textContent && !msg.textContent.includes('Đang xử lý')")
    assert 'Đã qua' in p.locator('#msg').inner_text(),p.locator('#msg').inner_text()[:500]
    final=save('Word chính thức',code+'-final.docx')
    assert len(final.inline_shapes)==1 and any(len(t.columns)==(5 if no==1 else 8) and t.cell(0,1).text=='Tên trường' for t in final.tables)
    if no==5:
     assert 'Số ngày cần đạt — 14' in p.evaluate("d.features.find(f=>f.key===8).generated.rules")
     assert p.evaluate('d.screens[0].pics[0].history.length')==1
    if no==4:
     save('Lưu ZIP kèm ảnh','Birthday.zip')
     before=p.evaluate('d')
    (art/'logs'/f'{width}-{code}-network.json').write_text(json.dumps(dict(errors=errors,calls=calls),ensure_ascii=False),'utf8')
    assert not errors and all(s<400 and u not in ('ai','vision') for s,u in calls),(errors,calls[-5:])
    if no==4:
     section=next(t for t in final.tables if t.cell(0,0).text=='User Story' and t.cell(0,1).text=='Điểm danh')
     assert '14 ngày' not in section.rows[-1].cells[1].text
    assert 'Kiểm tra lại điều kiện' in final._element.xml
    c.tracing.stop(path=art/'traces'/f'{width}-{code}-pass.zip')
    print('RESULT',width,code,'PASS',flush=True)
   except Exception:
    traceback.print_exc();failed.append(code);shot('failure');print('RESULT',width,code,'FAIL',errors,flush=True)
    c.tracing.stop(path=art/'traces'/f'{width}-{code}-failure.zip')
   finally:
    browser.close()
    if no==4:
     server.shutdown();server.server_close()
     studio.ROOT=Path(f'.clean-{width}');server=start()
server.shutdown();server.server_close()
assert not failed,failed
