"""Run with the app stopped. Optional argument: Word file containing PNG designs."""
import sys,shutil,tempfile,subprocess,threading,os,zipfile,json,io
from pathlib import Path
from unittest.mock import patch
from playwright.sync_api import sync_playwright
from app import Handler,ThreadingHTTPServer,Document,studio,vision,word,gaps
from PIL import Image
url='http://127.0.0.1:8765'
with tempfile.TemporaryDirectory() as tmp,ThreadingHTTPServer(('127.0.0.1',8765),Handler) as server:
    root=Path(tmp)
    # The isolated runner regenerates sample JSON and its embedded Excel images together.
    sample_assets=studio.ROOT
    studio.ROOT=vision.ROOT=root/'cache'
    studio.ROOT.mkdir()
    for asset in sample_assets.glob('*.image'):
        shutil.copy2(asset,studio.ROOT/asset.name)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    subprocess.run(['node','tests/legacy/workflow.js'],env=dict(os.environ,BA_TEST_OUT=str(root/'ok.json')),check=True)
    if len(sys.argv)>1:
        z=zipfile.ZipFile(sys.argv[1])
        for n,name in enumerate([i for i in z.namelist() if 'media/' in i and i.endswith('.png')][:2]):
            (root/f'{n}.png').write_bytes(z.read(name))
    else:
        for n in range(2):Image.new('RGB',(600,400),['navy','teal'][n]).save(root/f'{n}.png')
    if not os.getenv('BA_BROWSER'):
        mock=dict(diff='V2',rows=[dict(cells=['Nút kiểm thử','','','','','','Ghi đè'],boxes={}),dict(cells=['Nút mới','','','','','','Mô tả'],boxes={})],questions=[dict(text='Xác nhận?',options=['Có'])])
        payload=dict(choices=[dict(message=dict(content=json.dumps(mock)))],usage=dict(total_tokens=120,prompt_tokens=90,completion_tokens=30))
        with patch.dict(os.environ,OPENAI_API_KEY='mock'),patch('ai.vision.urllib.request.urlopen',return_value=io.StringIO(json.dumps(payload))) as call:
            subprocess.run(['node','tests/legacy/studio_flow.js',tmp],check=True)
            assert call.call_count==1
        doc=Document(root/'result.docx')
        assert len(doc.inline_shapes)==1
        assert any('Nút kiểm thử' in c.text for t in doc.tables for row in t.rows for c in row.cells)
        shutil.rmtree(studio.ROOT)
        data=studio.unpack((root/'archive.zip').read_bytes())
        assert not gaps(data) and len(list(studio.ROOT.glob('*.png')))==2
        print('PASS Word image and table, cache and restore to clean storage')
        server.shutdown()
        sys.exit(0)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('BA_CHROME'),args=['--no-sandbox'])
        p=browser.new_page()
        p.set_default_timeout(6000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('dialog',lambda dlg:dlg.accept())
        p.goto(url)
        p.wait_for_selector('#empty')
        def load(f):
            p.locator('header input').set_input_files(str(f))
            p.wait_for_selector('nav')
            p.locator('nav button').nth(4).click()
        load(root/'ok.json')
        p.get_by_text('Đề xuất từ US').click()
        def run(cmd):return p.evaluate('()=>UI.act('+json.dumps(cmd)+')')
        p.locator('#drop input[type=file]').first.set_input_files(str(root/'0.png'))
        p.wait_for_function('document.querySelector("#plan")?.style.width')
        run('row')
        p.locator('#line0 input').first.fill('Nút kiểm thử')
        p.locator('#line0 textarea').fill('Mô tả đã kiểm tra')
        p.locator('#plan').evaluate("c=>c.scrollIntoView({block:'center'})")
        p.wait_for_function('document.querySelector("#plan")?.style.width')
        b=p.locator('#plan').bounding_box()
        p.mouse.move(b['x']+20,b['y']+15);p.mouse.down();p.mouse.move(b['x']+100,b['y']+60);p.mouse.up()
        assert p.evaluate('Object.keys(d.screens[0].rows[0].boxes).length')==1
        run('sign')
        data=p.evaluate('d')
        assert not gaps(data),gaps(data)
        doc=Document(io.BytesIO(word(data,True)))
        assert len(doc.inline_shapes)==1
        assert any('Nút kiểm thử' in c.text for t in doc.tables for row in t.rows for c in row.cells)
        data['features'][next(i for i,f in enumerate(data['features']) if f['status']=='CONFIRMED')]['rules']+='abc'
        assert studio.problems(data)
        try:word(data,True);raise AssertionError()
        except ValueError:pass
        print('PASS region, linked US, approval, Word image/table, stale block')
        run('lock:0')
        p.locator('#drop input[type=file]').last.set_input_files(str(root/'1.png'))
        p.wait_for_selector('text=Xem bản trước')
        assert p.evaluate('d.screens[0].rows[0].pending')
        mock=dict(diff='V2',rows=[dict(cells=['Nút kiểm thử','','','','','','Ghi đè'],boxes={}),dict(cells=['Nút mới','','','','','','Mô tả'],boxes={})],questions=[dict(text='Xác nhận?',options=['Có'])])
        payload=dict(choices=[dict(message=dict(content=json.dumps(mock)))],usage=dict(total_tokens=120,prompt_tokens=90,completion_tokens=30))
        with patch.dict(os.environ,OPENAI_API_KEY='mock'),patch('ai.vision.urllib.request.urlopen',return_value=io.StringIO(json.dumps(payload))) as call:
            p.evaluate("localStorage['ba.ai.v1']=JSON.stringify({config:{...AICore.defaults,provider:'api',api:true},history:[],notes:{}})")
            run('compare');run('cancel');run('compare');assert call.call_count==1
            run('apply')
        assert p.evaluate("d.screens[0].rows.length===2 && d.screens[0].rows[0].cells[6]==='Mô tả đã kiểm tra'")
        run('answer:0:0');run('clear:0');run('sign')
        assert not gaps(p.evaluate('d'))
        print('PASS version change, mock Vision, cache, lock, question')
        with p.expect_download() as down:run('zip')
        down.value.save_as(root/'archive.zip')
        shutil.rmtree(studio.ROOT)
        p.evaluate('localStorage.clear()');p.reload();p.wait_for_selector('#empty')
        load(root/'archive.zip')
        p.wait_for_selector('#line1')
        assert not gaps(p.evaluate('d'))
        assert len(list(studio.ROOT.glob('*.png')))==2
        run('line:1');run('split');run('copy');run('delete')
        assert not errors,errors
        print('PASS ZIP restored on empty storage, split, copy, delete')
        browser.close()
    server.shutdown()
