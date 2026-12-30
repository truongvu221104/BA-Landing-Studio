"""Exercise the real local HTTP/UI. Simulate the Lark edit in python-docx."""
from pathlib import Path
import os, tempfile, threading
from playwright.sync_api import sync_playwright, expect
from docx import Document
from openpyxl import Workbook
from unittest.mock import patch

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    os.environ['BA_HOME']=str(root/'home')
    from backend.app import Handler, ThreadingHTTPServer
    from backend.shared import Service
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server,sync_playwright() as pw:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'))
        p=browser.new_page()
        p.set_default_timeout(10000)
        errors=[]
        p.on('response',lambda r:errors.append((r.url,r.status)) if r.status>=400 else None)
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.on('dialog',lambda d:d.accept())
        p.goto('http://127.0.0.1:'+str(server.server_port))
        p.wait_for_selector('#empty')
        def click(name):
            p.get_by_role('button',name=name,exact=True).first.click()
        def done():
            expect(p.locator('#kgMessage')).to_have_text('Đã xử lý xong.')
        click('Thư viện')
        click('Cấu hình')
        p.locator('[name=path]').fill(str(root/'team'))
        p.locator('[name=name]').fill('QA')
        click('Khởi tạo thư mục trống')
        done()
        click('Đóng góp')
        f=Document()
        f.add_paragraph('BR01 Điểm danh liên tiếp 7 ngày')
        f.save(root/'final.docx')
        for k in ['project','title','version']:
            p.locator('[name='+k+']').fill('QA')
        p.locator('[name=doc]').set_input_files(root/'final.docx')
        click('Đọc tài liệu')
        done()
        p.locator('[name=decision]').select_option('accept')
        p.locator('#kgInclude').check()
        click('Tạo đóng góp')
        done()
        p.locator('#kg details summary').first.click()
        click('Gửi đóng góp')
        done()
        click('Quản lý')
        click('Tải danh sách đóng góp')
        done()
        p.locator('#kg details summary').first.click()
        click('Duyệt')
        done()
        p.locator('#kg details summary').first.click()
        click('Phát hành')
        done()
        expect(p.locator('#kg')).to_contain_text('Published')
        peer=Service(root/'peer')
        assert peer.request(dict(op='connect',path=str(root/'team'),name='BA2',startup=True))['local']['version']==2
        click('Tài liệu mẫu')
        p.locator('#kg details summary').first.click()
        with p.expect_download() as dw:click('Tải DOCX đã duyệt')
        assert dw.value.path().read_bytes()==(root/'final.docx').read_bytes()
        click('← Dự án')
        w=Workbook()
        w.active.append(['Tên Landing','QA'])
        w.active.append(['Điểm danh'])
        w.save(root/'order.xlsx')
        p.locator('header input').set_input_files(root/'order.xlsx')
        p.wait_for_function("d?.libraryVersion===2")
        assert p.evaluate("d.features.some(f=>f.fields.some(q=>q.id.startsWith('shared_')))")
        p.reload()
        p.wait_for_function("d?.libraryVersion===2")
        p.wait_for_selector('nav')
        expect(p.locator('#sharedStatus')).to_have_text('Đã kết nối · v2')
        p.wait_for_load_state('networkidle')
        assert not errors,errors
        browser.close()
        server.shutdown()
        print('PASS import, review, publish, sync, Excel reuse and reload')
