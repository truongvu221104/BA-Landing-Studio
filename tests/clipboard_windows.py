"""Opt-in QA only. Touch only the test clipboard content. Do not dump existing data."""
import ctypes,sys,os,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from app import ThreadingHTTPServer,Handler
assert sys.platform=='win32'
u=ctypes.windll.user32
seq=u.GetClipboardSequenceNumber
port=int(os.environ['QA_PORT'])
with ThreadingHTTPServer(('127.0.0.1',port),Handler) as srv,sync_playwright() as pw:
 threading.Thread(target=srv.serve_forever,daemon=True).start()
 b=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'),headless=False,args=['--window-position=-18000,-18000'])
 try:
  p=b.new_page();p.set_default_timeout(7000)
  p.goto(f'http://127.0.0.1:{port}')
  p.get_by_text('Thử với mẫu T031').click()
  p.locator('nav button').nth(5).click()
  p.locator('#f0 summary').click()
  source=p.locator('#f0 textarea').first;dest=p.locator('#f0 textarea').last
  for i,value in enumerate(['Tiếng Việt • QA','Dòng 1\nDòng 2 & < > " %','Gói\tLượt\nQA\t3']):
   source.fill(value);source.focus();p.keyboard.press('Control+a')
   initial=seq();p.keyboard.press('Control+c');p.wait_for_timeout(150)
   test_seq=seq()
   if test_seq==initial:raise RuntimeError('Không xác minh được Clipboard Windows')
   dest.fill('');dest.focus()
   if seq()!=test_seq:raise RuntimeError('Clipboard đã thay đổi, bỏ qua thao tác dán')
   p.keyboard.press('Control+v')
   assert dest.input_value()==value
   print('PASS Windows clipboard',i+1,flush=True)
 finally:b.close();srv.shutdown()
