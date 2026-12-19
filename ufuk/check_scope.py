"""Desktop archive and live observer smoke tests with a disposable station."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright,expect
from .desktop import serve
from .journal import BASE
from .station import Station

def check(live=False):
    with TemporaryDirectory() as tmp,serve(Station(Path(tmp))) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(channel='chrome')
        p=browser.new_page(viewport=dict(width=1440,height=930))
        p.set_default_timeout(60000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text) if m.type=='warning' and 'Error:' in m.text else None)
        try:
            p.goto(f'http://127.0.0.1:{server.server_port}/')
            if live:
                p.click('#settings')
                p.select_option('#preset','straits-balance')
                p.select_option('#length','100')
                p.select_option('#rate','1')
                p.click('#options .primary')
                p.click('#start')
                p.wait_for_selector('#webPanel')
                p.click('#scopeOpen')
            else:
                p.click('#scopeArchive')
                p.wait_for_selector('#scopeRun option',state='attached')
                p.select_option('#scopeRun','V-Bal4-Straits-160000-162000')
                expect(p.locator('#scopeSource')).to_have_text('V-Bal4-Straits-160000-162000',timeout=12000)
            p.wait_for_selector('.scopePlot')
            out=BASE/'history/.work'
            out.mkdir(exist_ok=True)
            p.screenshot(path=out/('live5.png' if live else 'desk5.png'))
            p.click('#scopeLive')
            expect(p.locator('#scopeState')).to_have_text('Sabit adım')
            pos=p.input_value('#scopeAt')
            for i,label in enumerate(['Ana canlı','Av başarısı','Üreticiler','Yalıtım','Yaşama alanı','Canlı','sonuç','Sinir ağı']):
                p.locator('#scopeTabs button').nth(i).click()
                expect(p.locator('#scopeContent')).to_contain_text(label,ignore_case=True)
            assert p.input_value('#scopeAt')==pos
            if not live:
                p.locator('#scopeTabs button').nth(5).click()
                p.click('#scopeBrain')
                p.select_option('#specPick',index=1)
                p.wait_for_selector('.networkPlot')
                assert p.locator('.networkPlot circle').count()>20
                p.locator('.networkPlot').scroll_into_view_if_needed()
                p.wait_for_timeout(230)
                p.screenshot(path=out/'brain5.png')
                p.select_option('#specPick',index=p.locator('#specPick option').count()-1)
                expect(p.locator('#scopeContent')).to_contain_text('Yüzme / algı')
                p.click('button[data-list]')
                p.select_option('#scopeSpan','2000')
                expect(p.locator('#scopeRange')).to_contain_text('2.000 adım')
                p.locator('#scopeTabs button').nth(6).click()
                p.select_option('#scopeTools select','2')
                p.wait_for_selector('button[data-jump]')
                p.locator('button[data-jump]').first.click()
                expect(p.locator('#scopeAt')).not_to_have_value('162000')
                p.locator('#scopeTabs button').nth(5).click()
                p.locator('button[data-ind]').first.click()
                expect(p.locator('#scopeContent')).to_contain_text('Ebeveynler')
            p.locator('#scopeTabs button').nth(3).click()
            p.set_viewport_size(dict(width=390,height=844))
            p.screenshot(path=out/('live5-mobile.png' if live else 'desk5-mobile.png'))
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth && document.getElementById('scope').scrollWidth<=document.getElementById('scope').clientWidth")
            p.click('#scopeClose')
            if live:
                p.set_viewport_size(dict(width=1440,height=930))
                p.click('#stop')
                expect(p.locator('#watchStatus')).to_contain_text('Kaydedildi',timeout=60000)
            assert not errors,errors
            print('OK', 'live' if live else 'archive','eight tabs, selection, mobile')
        finally:
            if errors: print(errors[:3])
            browser.close()
            server.shutdown()
            if server.session.worker and server.session.worker.is_alive():
                server.session.command(dict(op='stop',id=server.session.status['id']))
                server.session.worker.join(90)


if __name__=='__main__':
    import sys
    check('--live' in sys.argv)
