"""Edge with a disposable profile. Never open a real conversation."""
from app import *
from playwright.sync_api import sync_playwright
port=int(os.environ['QA_PORT'])
url=f'http://127.0.0.1:{port}'
with ThreadingHTTPServer(('127.0.0.1',port),Handler) as server,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 browser=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'))
 try:
  p=browser.new_page()
  p.set_default_timeout(4500)
  p.on('dialog',lambda dialog:dialog.accept())
  external=[]
  p.on('request',lambda req:external.append(req.url) if not req.url.startswith(url) or req.url.endswith(('/ai','/vision')) else None)
  p.goto(url)
  p.get_by_text('Thử với mẫu T031').click()
  p.wait_for_selector('nav')
  def action(name):
   p.locator(f'#aiPanel [data-action="{name}"]').first.click()
  p.locator('nav button').first.click()
  p.get_by_role('button',name='Phân tích thêm với AI',exact=True).click()
  p.fill('#ai-url','https://chatgpt.com.evil/c/test')
  assert p.locator('[data-action=save]').is_disabled()
  assert p.locator('#ai-url').get_attribute('aria-invalid')=='true'
  p.fill('#ai-url','https://chatgpt.com/c/qa')
  action('save')
  p.wait_for_selector('#ai-target')
  p.reload()
  p.wait_for_selector('nav')
  assert not p.evaluate('StudioAI.paid()')
  for j in range(7):
   p.locator('nav button').nth(j).click()
   before=p.evaluate('JSON.stringify(d)')
   p.evaluate("StudioAI.run('work')")
   text=p.locator('#ai-prompt').input_value()
   req=p.evaluate("JSON.parse(localStorage['ba.ai.v1']).active")
   assert req['tab']==[0,2,1,3,6,5,4][j]
   assert req['ids']['requestId'] in text
   p.evaluate("StudioAI.run('work')")
   assert p.locator('#ai-prompt').input_value()==text
   if not j:
    action('sent')
    p.get_by_text('Kiểm tra lại Project',exact=False).wait_for()
    assert not p.evaluate("JSON.parse(localStorage['ba.ai.v1']).active.sent")
   p.check('#ai-target')
   action('sent')
   p.wait_for_function("!!JSON.parse(localStorage['ba.ai.v1']).active.sent")
   if not j:
    p.reload()
    p.wait_for_selector('nav')
    p.evaluate("StudioAI.run('work')")
    assert p.locator('#ai-prompt').input_value()==text
   obj=p.evaluate("""()=>{
    const r=JSON.parse(localStorage['ba.ai.v1']).active,t=AICore.templates[r.tab]
    const item=Object.fromEntries(t.fields.map(k=>[k,t.enums[k]?.[0]||(t.arrays.includes(k)?['A','Khác']:'QA')]))
    Object.assign(item,{title:'<img src=x onerror=alert(1)>',source:'S1'})
    if(!r.tab){item.quote='meta';item.classification='Suy luận'}
    return {...r.ids,status:'success',warnings:[],unresolvedQuestions:[],references:['S1'],data:{items:[item]}}
   }""")
   p.fill('#ai-raw',json.dumps(obj))
   action('validate')
   p.wait_for_selector('#ai-verified')
   assert p.locator('#ai-review img').count()==0
   p.check('#ai-verified')
   if not j:p.check('#ai-pick0')
   if j:action('all')
   action('apply')
   p.wait_for_selector('[data-action=undo]')
   if j in (2,3):
    p.fill('#ai-answer0','Câu trả lời QA')
    action('lock-0')
    p.get_by_text('🔒 Câu trả lời QA').wait_for()
    action('undo')
    p.wait_for_selector('#ai-answer0')
    action('close')
    continue
   action('undo')
   p.wait_for_selector('[data-action=undo]',state='detached')
   action('close')
   assert before==p.evaluate('JSON.stringify(d)')
  p.evaluate("StudioAI.run('work')")
  p.check('#ai-target');action('sent')
  p.fill('#ai-raw','bad')
  action('close');p.evaluate("StudioAI.run('work')")
  assert p.input_value('#ai-raw')=='bad'
  action('validate')
  p.get_by_text('JSON không hợp lệ.',exact=False).wait_for()
  p.evaluate("d.features[0].name='Changed'")
  action('validate')
  p.get_by_text('Order hoặc dự án đã đổi.',exact=False).wait_for()
  action('cancel')
  p.wait_for_selector('[data-action=clear]',state='attached')
  p.get_by_text('Quản lý dữ liệu').click()
  action('clear')
  action('settings')
  action('edit');p.get_by_text('Cài đặt nâng cao').click()
  action('test')
  sample=p.locator('#ai-prompt').input_value()
  assert 'TEST' in sample and 'T031' not in sample
  r=p.evaluate("JSON.parse(localStorage['ba.ai.v1']).active")
  p.check('#ai-target');action('sent')
  item=dict(title='OK',detail='OK',source='S1',result='OK')
  p.fill('#ai-raw',json.dumps(dict(r['ids'],status='success',warnings=[],references=['S1'],unresolvedQuestions=[],data=dict(items=[item]))))
  action('validate')
  action('done')
  p.wait_for_selector('[data-action=clear]',state='attached')
  action('settings')
  p.set_viewport_size({'width':390,'height':844})
  assert p.evaluate('document.querySelector("#aiPanel").scrollWidth<=document.querySelector("#aiPanel").clientWidth')
  p.set_viewport_size({'width':1366,'height':768})
  action('disconnect')
  p.wait_for_function("JSON.parse(localStorage['ba.ai.v1']).config.url===''")
  action('close')
  assert not external,external
  for path in ['/ai','/vision','/shared']:
   assert p.request.post(url+path,headers={'Origin':url},data={'op':'advice'}).status==403
  print('PASS manual round trip x7, stale, reload, URL, no paid fallback, XSS, rollback, API gate')
 finally:
  browser.close()
  server.shutdown()
