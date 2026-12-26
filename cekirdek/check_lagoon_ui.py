"""Playwright smoke test for the portable recording and an isolated local session."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
from threading import Thread,Lock
from http.server import ThreadingHTTPServer
from lagoon_view import Session,Viewer

def check(url,live):
    page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_default_timeout(5000)
    page.goto(url)
    page.wait_for_load_state('networkidle')
    page.wait_for_function("document.querySelector('#prey').innerText==='24'")
    click=lambda id:page.locator('#'+id).click()
    click('next')
    page.wait_for_function("document.querySelector('#step b').innerText!=='0'")
    click('individual')
    click('follow')
    assert page.locator('#fit').inner_text()=='2×'
    if live:
        with page.expect_download() as file:
            click('genome')
        assert json.loads(file.value.path().read_text())['brain']['edges']
        click('bookmark')
        page.wait_for_function("!document.querySelector('#restore').disabled")
        click('found')
        click('startLine')
        page.wait_for_function("document.querySelector('#badge').innerText.startsWith('Kurucu')")
        click('play')
        click('restore')
        page.wait_for_function("document.querySelector('#step b').innerText==='1'")
        click('settings')
        page.uncheck('#f-flocking')
        click('tune')
        page.wait_for_function("!document.querySelector('#modal').open")
        click('settings')
        assert not page.is_checked('#f-flocking')
        page.fill('#f-seed','88')
        page.set_input_files('#import',file.value.path())
        click('new')
        page.wait_for_function("document.querySelector('#seed').innerText.includes('88')")
        assert page.locator('#badge').inner_text().startswith('Kurucu')
        click('play')
    else:
        click('general')
        click('fit')
        page.locator('#scrub').fill('750')
        assert page.locator('#prey').inner_text()=='55'
        page.screenshot(path=Path(__file__).resolve().parents[1]/'medya/Lagoon-preview.png')
        page.locator('#scrub').fill('1500')
        assert page.locator('#pred').inner_text()=='15'
        click('play')
        page.wait_for_function("document.querySelector('#step b').innerText==='2'")
        click('play')
    for width,height in [(1280,720),(390,844)]:
        page.set_viewport_size(dict(width=width,height=height))
        page.wait_for_timeout(150)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        click('settings')
        click('close')
    assert not errors,errors
    page.close()
    print('OK', 'live' if live else 'offline')

if __name__=='__main__':
    with sync_playwright() as pp:
        browser=pp.chromium.launch()
        check((Path(__file__).resolve().parents[1]/'raporlar/Lagun.html').resolve().as_uri(),False)
        with ThreadingHTTPServer(('127.0.0.1',0),Viewer) as server:
            server.session=Session(62)
            server.token='test'
            server.guard=Lock()
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                check('http://127.0.0.1:'+str(server.server_port),True)
            finally:
                server.shutdown()
        browser.close()
