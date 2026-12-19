"""Replay a recorded harvest and step across a verified experiment boundary."""
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from .desktop import serve
from .journal import BASE
from .station import Station


def check():
    dest=BASE/'history/.work'
    dest.mkdir(exist_ok=True)
    with TemporaryDirectory() as temp,serve(Station(Path(temp))) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(channel='chrome')
        page=browser.new_page(viewport=dict(width=1440,height=1000))
        errors=[]
        bundles=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda req:bundles.append(req.url) if req.url.endswith('ocean.js') else None)
        page.set_default_timeout(40000)
        try:
            url=f'http://127.0.0.1:{http.server_port}/'
            page.goto(url)
            page.click('#scopeArchive')
            page.wait_for_selector('#scopeRun option',state='attached')
            page.select_option('#scopeRun','V-Bal4-Straits-160000-162000')
            expect(page.locator('#scopeAt')).to_have_value('162000')
            page.click('#showMap')
            expect(page.locator('#flat')).to_be_visible()
            expect(page.locator('#step')).to_have_text('162.000')
            page.click('#playNext')
            expect(page.locator('#step')).to_have_text('162.001')
            page.click('#playPrev')
            expect(page.locator('#step')).to_have_text('162.000')
            page.click('#playToggle')
            expect(page.locator('#playSeek')).to_have_value(re.compile('^16200[3-9]$'))
            page.click('#playToggle')
            expect(page.locator('#playToggle')).to_have_text('Oynat')
            assert not bundles
            page.click('#mode')
            expect(page.locator('#water')).to_be_visible()
            page.fill('#playAt','162000')
            page.locator('#playAt').press('Enter')
            expect(page.locator('#step')).to_have_text('162.000')
            page.click('#scopeOpen')
            expect(page.locator('#scopeAt')).to_have_value('162000')
            page.select_option('#scopeSpan','2000')
            expect(page.locator('#scopeRange')).to_contain_text('2.000 adım')
            tabs=page.locator('#scopeTabs button')
            tabs.nth(6).click()
            page.select_option('#scopeTools select','2')
            jump=page.locator('button[data-jump]').first
            jump.wait_for()
            t=jump.get_attribute('data-jump')
            jump.click()
            expect(page.locator('#playSeek')).to_have_value(t)
            expect(page.locator('#scopeAt')).to_have_value(t)
            tabs.nth(1).click()
            expect(page.locator('#scopeContent')).to_contain_text('Av başarısı')
            page.wait_for_timeout(500)
            page.screenshot(path=dest/'playback5.png')
            expect(page.locator('#huntSummary')).to_contain_text('ortak av')
            page.click('#huntClip')
            expect(page.locator('#scope')).to_be_hidden()
            expect(page.locator('#markers .hunter')).to_have_count(2)
            expect(page.locator('#markers .target')).to_be_visible()
            page.wait_for_timeout(650)
            page.screenshot(path=dest/'hunt5.png')
            expect(page.locator('#playToggle')).to_have_text('Oynat')
            expect(page.locator('#playSeek')).to_have_value(t)
            page.click('#mode')
            page.click('#playPrev')
            expect(page.locator('#markers .target')).to_be_visible()
            page.screenshot(path=dest/'huntmap5.png')
            expect(page.locator('#flat')).to_be_visible()
            page.set_viewport_size(dict(width=390,height=844))
            assert page.evaluate("document.querySelector('#controls').scrollWidth<=innerWidth")
            page.click('#homeLink')
            page.goto(url+'#izle=V-Bal4-Reference-160000-162000&adim=160001')
            page.reload()
            expect(page.locator('#step')).to_have_text('160.001')
            assert len(bundles)==1
            assert not list(Path(temp).iterdir()) and http.session.worker is None
            assert not errors,errors
            print('OK read-only 2D and 3D playback, cross-segment seek, hunt at',t)
        finally:
            if errors:print(errors[:3])
            browser.close()
            http.shutdown()


if __name__=='__main__':
    check()
