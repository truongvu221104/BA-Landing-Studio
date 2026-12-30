from app import *
from playwright.sync_api import sync_playwright
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.drawing.image import Image as Drawing
from PIL import Image
from pathlib import Path

art=Path(os.environ['QA_ART'])/'screenshots'/'after'
art.mkdir(parents=True,exist_ok=True)
w=Workbook()
s=w.active
s.title='Nhiệm vụ'
s.append(['Tên Landing','Thử nghiệm'])
s.merge_cells('B1:D1')
s.append(['Nền tảng',1,'Web PC',0,'Mobile Web'])
s.append([None,None,0,'Tiêu đề',1,'Số lượt hiện có'])
s.append(['Số lượng',0,'Quà',1,'Hộp'])
s['C3'].comment=Comment('Ghi chú','QA')
s['A5']='Điểm danh'
s['F122']='Đăng nhập'
Image.new('RGB',(300,200),'green').save('image.png')
s.add_image(Drawing('image.png'),'A6')
w.save('QA.xlsx')
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 b=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'))
 p=b.new_page()
 p.set_default_timeout(5000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('response',lambda r:errors.append(r.url) if r.status>=400 or r.url.endswith(('/ai','/vision')) else None)
 p.goto('http://127.0.0.1:'+str(server.server_port))
 p.wait_for_selector('#empty')
 p.screenshot(path=art/'empty.png')
 p.locator('header input').set_input_files('QA.xlsx')
 p.wait_for_selector('.stats')
 assert p.evaluate("""async()=>{for(const w of [400,500,600,700])if(!(await document.fonts.load(w+' 14px "Be Vietnam Pro"','Đối chiếu nghiệp vụ')).length)return false;return true}""")
 def shot(name):
  for width,height in [(1280,720),(1366,768),(1440,900),(1536,864),(1920,1080),(2560,1440),(1024,820)]:
   p.set_viewport_size(dict(width=width,height=height))
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,width)
   p.screenshot(path=art/f'{name}-{width}.png')
 shot('order')
 p.locator('[data-key="Tên"]').click()
 p.locator('dialog input').fill('Sửa')
 p.screenshot(path=art/'editing.png')
 p.keyboard.press('Escape')
 assert p.evaluate("d.meta['Tên'].value")=='Thử nghiệm'
 p.locator('.stats button').first.click()
 assert p.evaluate("Array.from(flagPairs([{cell:'A3',value:'1'},{cell:'B3',value:'Thành phần'},{cell:'C3',value:'0'},{cell:'D3',value:'Tiêu đề'}]).keys()).join()==='2'")
 assert 'Đã chọn' in p.locator('#viewer').inner_text()
 assert p.evaluate("flagPairs(d.sheets[0].rows[4]).size===0 && contains('Điểm danh','diem danh')")
 p.wait_for_function('document.querySelector("#viewer img")?.naturalWidth>0')
 shot('business')
 p.get_by_text('Xem Excel gốc',exact=True).click()
 assert p.locator('td[colspan="3"]').count()==1
 p.evaluate("jump(0,'F122','F122')")
 assert p.locator('.hit').inner_text()=='Đăng nhập'
 shot('excel')
 p.locator('.stats button').nth(1).click()
 p.get_by_text('Thêm chức năng',exact=True).click()
 p.locator('dialog input').first.fill('Kiểm tra')
 p.locator('dialog button.on').click()
 p.wait_for_function("d.features.at(-1).name==='Kiểm tra'")
 assert p.evaluate('!!d.features.at(-1).uid')
 shot('features')
 p.locator('nav button').nth(1).click()
 p.locator('.rail button[data-feature]').first.click()
 shot('comparison')
 p.get_by_text('Chọn và sửa trước',exact=True).first.click()
 p.screenshot(path=art/'preview.png')
 p.keyboard.press('Escape')
 p.locator('nav button').first.click()
 p.locator('.rail button').filter(has_text='Cần xác nhận VH').click()
 p.screenshot(path=art/'waiting.png')
 p.locator('.stats button').nth(1).click()
 p.get_by_text('Ngoài phạm vi',exact=True).and_(p.locator('button')).last.click()
 assert p.evaluate("d.features.at(-1).status==='NOT_APPLICABLE'")
 p.get_by_text('Khôi phục',exact=True).last.click()
 assert p.evaluate("d.features.at(-1).status!=='NOT_APPLICABLE'")
 before=p.evaluate("d")
 with p.expect_download() as dl:
  p.locator('nav button').last.click()
  p.get_by_text('Lưu ZIP kèm ảnh').click()
 archive=art.parent.parent/'documents'/'embedded.zip'
 dl.value.save_as(archive)
 p.locator('header input').set_input_files(archive)
 p.wait_for_selector('.stats')
 assert p.evaluate('d')==before
 assert studio.embedded_path(before['sheets'][0]['embedded'][0]['hash']).is_file()
 assert not errors,errors
 b.close()
 server.shutdown()
