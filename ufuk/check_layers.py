"""Smoke-test Lagün with disposable mobile food journals and the real mobile food population."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright, expect

from .desktop import serve
from .journal import BASE
from .station import Station


def check(preset='straits-web2'):
    with TemporaryDirectory() as tmp, serve(Station(Path(tmp))) as http, sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
        p=browser.new_page(viewport={'width':1440,'height':960})
        p.set_default_timeout(120000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        try:
            p.goto(f'http://127.0.0.1:{http.server_port}/')
            p.click('#settings')
            p.select_option('#preset',preset)
            p.select_option('#length','100')
            p.select_option('#rate','1')
            p.click('#options .primary')
            p.click('#start')
            p.wait_for_selector('#webPanel')
            p.click('#pause')
            expect(p.locator('#pause')).to_have_text('Devam et',timeout=20000)
            p.click('#webFlow')
            expect(p.locator('#smallWeb')).to_be_visible()
            expect(p.locator('#nutrients')).to_contain_text('Protein')
            assert p.is_visible('#water')
            assert len(http.session.picture['micro'])==sum(http.session.picture['m']['web']['small']['pop'])
            assert int(p.inner_text('#smallList0'))>0
            if 'race' in preset:
                expect(p.locator('#guardStats')).to_contain_text('Ani kaçış')
                expect(p.locator('#capacityStats')).to_contain_text('3.072')
            if 'web2' not in preset:
                expect(p.locator('#shelterStats')).to_be_visible()
                expect(p.locator('#sheltered')).to_contain_text('/')
                expect(p.locator('#smallGeneration')).to_contain_text('kuşak')
            else:
                expect(p.locator('#shelterStats')).to_be_hidden()
            p.screenshot(path=BASE/f'history/.work/{preset}-lagun.png')
            p.click('#mode')
            expect(p.locator('#flat')).to_be_visible()
            p.click('#food')
            p.click('#food')
            p.click('#mode')
            expect(p.locator('#water')).to_be_visible()
            p.click('#webDiet')
            expect(p.locator('#dietList8')).to_be_visible()
            p.click('#stop')
            expect(p.locator('#watchStatus')).to_contain_text('Kaydedildi',timeout=90000)
            assert not errors,errors
            print('Lagün · small animals, stores, diet, 3D, map and save passed')
        finally:
            browser.close()
            http.shutdown()
            if http.session.worker and http.session.worker.is_alive():
                http.session.command(dict(op='stop',id=http.session.status['id']))
                http.session.worker.join(100)


if __name__=='__main__':
    check()
    check('reference-web3')
    check('straits-race')
