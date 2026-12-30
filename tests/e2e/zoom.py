from app import *
from playwright.sync_api import sync_playwright
import json
art=Path(os.environ['QA_ART'])
port=int(os.environ['QA_PORT'])
with ThreadingHTTPServer(('127.0.0.1',port),Handler) as server,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 import math
 try:
  for expected in (100,80,125,150):
   profile=Path('zoom-'+str(expected)).absolute()
   (profile/'Default').mkdir(parents=True,exist_ok=True)
   level=math.log(expected/100,1.2)
   (profile/'Default'/'Preferences').write_text(json.dumps({'partition':{'default_zoom_level':{'x':level}},'profile':{'default_zoom_level':level}}))
   with pw.chromium.launch_persistent_context(str(profile),executable_path=os.getenv('BA_CHROME'),no_viewport=True,headless=False,args=['--window-position=-18000,-18000','--window-size=1400,900']) as context:
    p=context.pages[0];p.set_default_timeout(10000)
    p.goto('http://127.0.0.1:'+str(port));p.get_by_text('Thử với mẫu T031').click()
    p.locator('nav button').nth(4).click();p.get_by_text('Đề xuất từ US').click()
    ratio,w,overflow=p.evaluate('[devicePixelRatio,innerWidth,document.documentElement.scrollWidth-innerWidth]')
    if expected==100:initial=ratio
    print('ZOOM',expected,ratio/initial,w,overflow,flush=True)
    p.screenshot(path=art/'screenshots'/f'zoom-{expected}.png')
   assert abs(ratio/initial*100-expected)<2 and overflow<=1
 finally:server.shutdown()
