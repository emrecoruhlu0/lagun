from playwright.sync_api import sync_playwright
from pathlib import Path
from threading import Thread,Lock
from http.server import ThreadingHTTPServer
from lagoon_view import Session,Viewer

def exercise(browser,url,live):
    page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_default_timeout(9000)
    page.goto(url)
    page.wait_for_load_state('networkidle')
    assert not errors,errors
    def click(key): page.locator('#'+key).click()
    assert page.inner_text('#popCount')=='29 canlı'
    if not live:
        click('compare')
        assert page.locator('#trialSeed option').count()==6
        page.select_option('#trialSeed','83')
        assert '8.858' in page.inner_text('#report')
        page.select_option('#controlGroup','2')
        assert 'leş yenebilir' in page.inner_text('#report')
        page.screenshot(path=Path(__file__).resolve().parents[1]/'medya/Tide-compare.png')
        click('close')
        click('events')
        assert page.locator('#eventNav button').count()==22
        click('close')
        click('jump')
        page.wait_for_function("document.querySelector('#step b').innerText==='1.391'")
        assert '#53' in page.inner_text('#name')
        page.screenshot(path=Path(__file__).resolve().parents[1]/'medya/Tide-hunt.png',full_page=True)
        click('general')
        click('fit')
        page.locator('#scrub').fill('2700')
        page.screenshot(path=Path(__file__).resolve().parents[1]/'medya/Tide-overview.png',full_page=True)
        click('settings')
        click('close')
    else:
        click('settings')
        page.uncheck('#f-allow_hunts')
        page.uncheck('#f-diet_mutation')
        page.fill('#f-seed','16')
        click('new')
        page.wait_for_function("document.querySelector('#seed').innerText.includes('16')")
        click('play')
        click('settings')
        assert not page.is_checked('#f-diet_mutation')
        assert not page.is_checked('#f-allow_hunts')
        click('close')
        click('individual')
        with page.expect_download() as download: click('genome')
        import json
        assert json.loads(download.value.path().read_text())['role']=='organism'
        click('bookmark')
        page.wait_for_function("!document.querySelector('#restore').disabled")
        click('found')
        click('startLine')
        page.wait_for_function("document.querySelector('#badge').innerText.startsWith('Kurucu')")
        click('play')
        click('restore')
        page.wait_for_function("!document.querySelector('#badge').innerText.startsWith('Kurucu')")
        click('settings')
        page.set_input_files('#import',download.value.path())
        click('new')
        page.wait_for_function("document.querySelector('#badge').innerText.startsWith('Kurucu')")
        click('play')
    page.set_viewport_size(dict(width=390,height=844))
    page.wait_for_timeout(250)
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    page.close()
    print('OK', 'live' if live else 'offline')

if __name__=='__main__':
    with sync_playwright() as pp:
        browser=pp.chromium.launch()
        exercise(browser,(Path(__file__).resolve().parents[1]/'raporlar/Serbest.html').resolve().as_uri(),False)
        with ThreadingHTTPServer(('127.0.0.1',0),Viewer) as server:
            server.session=Session(87,True)
            server.token='test'
            server.guard=Lock()
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                exercise(browser,'http://127.0.0.1:'+str(server.server_port),True)
            finally:
                server.shutdown()
        browser.close()
