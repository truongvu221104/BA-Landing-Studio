"""Isolated UI tests. Intercept clipboard and tab opening, never send Order data."""
import base64
import json
import math
import os
import threading
from pathlib import Path
from app import Handler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

port = int(os.environ["QA_PORT"])
url = f"http://127.0.0.1:{port}"
edge = os.getenv("BA_CHROME")
art = Path(os.environ["QA_ART"]) / "screenshots"
errors = []


def start(page):
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.set_default_timeout(8000)
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto(url)
    page.get_by_text("Thử với mẫu T031").click()
    page.locator("nav button").first.click()
    page.get_by_role("button", name="Phân tích thêm với AI", exact=True).click()
    page.wait_for_selector("#ai-url")


def layout(page):
    check = page.evaluate("""() => {
      const panel=document.querySelector('#aiPanel')
      const content=panel.querySelector('.content')
      const footer=panel.querySelector('.actions').getBoundingClientRect()
      return [document.documentElement.scrollWidth-innerWidth,
        panel.scrollWidth-panel.clientWidth,content.scrollWidth-content.clientWidth,
        footer.bottom-innerHeight,-footer.top,content.scrollHeight-content.clientHeight]
    }""")
    assert max(check[:5]) <= 1, check
    return check[5]


def exercise(p):
    def run(action):
        p.evaluate("op=>StudioAI.run(op)", action)

    start(p)
    assert p.locator("#ai-url").evaluate("e=>e===document.activeElement")
    p.keyboard.press("Escape")
    p.wait_for_selector("#aiPanel", state="hidden")
    assert "Phân tích thêm" in p.evaluate("document.activeElement.textContent")
    run("work")
    for entry in ("", "https://chatgpt.com/", "https://chatgpt.com/share/x",
                  "http://chatgpt.com/c/a", "https://user@chatgpt.com/c/a",
                  "https://chatgpt.com/c/a?q=1", "https://chatgpt.com.evil/c/a"):
        p.fill("#ai-url", entry)
        assert p.locator("[data-action=save]").is_disabled()
    for w, h in sizes:
        p.set_viewport_size(dict(width=w, height=h))
        overflow = layout(p)
        if w >= 1024:
            assert overflow <= 1
    target = "https://chatgpt.com/g/g-demo/c/qa"
    p.fill("#ai-url", target)
    run("save")
    assert p.locator("#ai-target").is_visible()
    req = p.evaluate("JSON.parse(localStorage['ba.ai.v1']).active")
    assert req["tab"] == 0
    p.evaluate("Promise.all([StudioAI.run('work'),StudioAI.run('work')])")
    assert req["ids"] == p.evaluate("JSON.parse(localStorage['ba.ai.v1']).active.ids")
    for w, h in sizes:
        p.set_viewport_size(dict(width=w, height=h))
        p.wait_for_function("aiPanel.matches(':modal')===(innerWidth<1280)")
        layout(p)
        if w >= 1280:
            assert p.evaluate("document.querySelector('main').getBoundingClientRect().right<=aiPanel.getBoundingClientRect().left")
    p.evaluate("""() => {
      window.open=(url)=>{window.opened=url;return null}
      Object.defineProperty(navigator,'clipboard',{value:{
        writeText:async()=>{throw new Error('denied')},
        readText:async()=>{throw new Error('denied')}
      }})
    }""")
    p.check("#ai-target")
    run("copy")
    assert p.locator("#ai-prompt").is_visible()
    assert not p.evaluate("window.opened")
    p.evaluate("navigator.clipboard.writeText=async text=>{window.copied=text}")
    run("copy")
    assert p.evaluate("window.opened") == target
    assert req["ids"]["requestId"] in p.evaluate("window.copied")
    assert not p.evaluate("JSON.parse(localStorage['ba.ai.v1']).active.sent")
    run("enter")
    run("paste")
    assert p.inner_text("#ai-error")
    p.fill("#ai-raw", "bad")
    run("validate")
    assert p.locator("#ai-copyError").is_visible()
    run("copyError")
    assert p.evaluate("window.copied") == p.inner_text("#ai-error")
    run("erase")
    assert not p.input_value("#ai-raw")
    obj = dict(req["ids"], status="success", warnings=[], references=["S1"],
               unresolvedQuestions=[], data=dict(items=[dict(title="Điều kiện", detail="Kiểm tra",
               source="S1", quote="meta", confidence="Cao", classification="Suy luận")]))
    for key in ("requestId", "projectId", "orderVersion", "step"):
        p.fill("#ai-raw", json.dumps({**obj, key:"wrong"}))
        run("validate")
        assert p.inner_text("#ai-error") and not p.locator("#ai-verified").count()
    p.fill("#ai-raw", "```json\n" + json.dumps(obj) + "\n```")
    run("validate")
    active = p.evaluate("JSON.parse(localStorage['ba.ai.v1']).active")
    assert not any(k in active for k in ("preview","raw","response"))
    p.check("#ai-pick0")
    run("close")
    run("home")
    assert p.is_checked("#ai-pick0")
    p.locator("nav button").nth(1).click()
    p.check("#ai-verified")
    run("apply")
    assert not p.evaluate("Object.keys(JSON.parse(localStorage['ba.ai.v1']).notes).length")
    p.locator("nav button").first.click()
    run("work")
    p.check("#ai-verified")
    run("apply")
    assert p.locator("[data-action=undo]").is_visible()
    run("remove-0")
    run("undo")
    assert p.locator("[data-action=remove-0]").is_visible()
    run("work")
    ids = p.evaluate("JSON.parse(localStorage['ba.ai.v1']).active.ids")
    p.check("#ai-target")
    run("sent")
    p.fill("#ai-raw", json.dumps(dict(ids, status="success", warnings=["Kiểm tra thủ công"],
        references=[], unresolvedQuestions=["VH xác nhận?"], data=dict(items=[]))))
    run("validate")
    assert not p.locator("[data-action=apply]").count()
    run("done")
    run("history")
    p.fill("#ai-query", "no-match-1234")
    assert "Không tìm thấy" in p.inner_text("#ai-list")
    p.fill("#ai-query", "T031")
    assert "Hoàn tất" in p.inner_text("#ai-list")
    run("settings")
    run("edit")
    p.context.set_offline(True)
    run("check")
    assert "ngoại tuyến" in p.inner_text("#ai-error")
    p.context.set_offline(False)
    run("settings")
    run("disconnect")
    data = p.evaluate("JSON.parse(localStorage['ba.ai.v1'])")
    assert not data["config"]["url"] and data["notes"] and data["history"]


sizes = [(360,800),(768,1024),(1024,768),(1366,768),(1440,900),(1920,1080)]
with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        browser = pw.chromium.launch(executable_path=edge)
        exercise(browser.new_page())
        browser.close()
        for zoom in (100,125,150,200):
            profile = Path("ai-zoom-" + str(zoom)).absolute()
            (profile/"Default").mkdir(parents=True)
            level = math.log(zoom/100, 1.2)
            (profile/"Default"/"Preferences").write_text(json.dumps({
                "partition":{"default_zoom_level":{"x":level}},
                "profile":{"default_zoom_level":level}
            }))
            with pw.chromium.launch_persistent_context(str(profile), executable_path=edge,
                    no_viewport=True, headless=True,
                    args=["--window-size=1400,900"]) as ctx:
                page = ctx.pages[0]
                start(page)
                ratio = page.evaluate("devicePixelRatio")
                if zoom == 100:
                    base = ratio
                assert abs(ratio/base*100-zoom) < 2
                layout(page)
                def capture(kind):
                    # Page.screenshot clips the browser surface to CSS pixels at native zoom.
                    session = ctx.new_cdp_session(page)
                    try:
                        image = session.send("Page.captureScreenshot", {"format":"png"})
                        content = base64.b64decode(image["data"])
                        (art / f"ai-{kind}-{zoom}.png").write_bytes(content)
                        assert len(content) > 12000
                    finally:
                        session.detach()
                page.evaluate("document.fonts.ready")
                capture("setup")
                page.fill("#ai-url", "https://chatgpt.com/c/qa")
                page.evaluate("StudioAI.run('save')")
                layout(page)
                capture("panel")
                print("PASS zoom",zoom,flush=True)
        assert not errors, errors
    finally:
        server.shutdown()
