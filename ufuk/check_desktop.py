"""Interactive desktop smoke test. Uses an isolated directory and the real 3D renderer."""
from pathlib import Path
import tempfile
import threading

from playwright.sync_api import sync_playwright, expect
from .desktop import serve, locate
from .journal import BASE
from .station import Station


def check():
    out = BASE / 'history' / '.work'
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, serve(Station(Path(tmp))) as http, sync_playwright() as pw:
        threading.Thread(target=http.serve_forever, daemon=True).start()
        url = f'http://127.0.0.1:{http.server_port}/'
        errors = []
        browser = pw.chromium.launch(channel='chrome', args=['--enable-gpu', '--use-angle=d3d11'])

        def page():
            p = browser.new_page(viewport={'width':1366,'height':768})
            p.set_default_timeout(35000)
            p.on('pageerror', lambda e:errors.append(str(e)))
            p.on('console', lambda m:errors.append(m.text[:200]) if m.type=='error' else None)
            p.goto(url)
            return p

        try:
            assert locate([0,http.server_port]) == (None,http.server_port)
            owner = page()
            owner.wait_for_selector('#start:enabled')
            assert owner.is_disabled('#join')
            owner.screenshot(path=out/'desktop.png')
            owner.set_viewport_size({'width':390,'height':844})
            assert owner.evaluate('document.body.scrollWidth<=innerWidth')
            owner.screenshot(path=out/'phone.png',full_page=True)
            owner.set_viewport_size({'width':1366,'height':768})
            owner.click('#settings')
            assert owner.input_value('#preset')=='web-late'
            owner.select_option('#length','100')
            owner.click('#options .primary')
            owner.click('#start')
            owner.wait_for_selector('#watch')
            owner.wait_for_selector('#waiting',state='hidden')
            owner.screenshot(path=out/'trophic.png')
            print('World',owner.inner_text('#stats'),errors,flush=True)
            assert owner.is_visible('#water')
            owner.select_option('#speed','1')
            owner.click('#pause')
            expect(owner.locator('#pause')).to_have_text('Devam et')
            owner.wait_for_selector('#webPanel')
            owner.click('#webGroups')
            expect(owner.locator('#splitNote')).to_contain_text('Tek popülasyon')
            for group in ('#ecoList','#formList'):
                assert sum(map(int,owner.locator(group+' b').all_inner_texts()))==int(owner.inner_text('#pop'))
            owner.locator('#ecoList button:enabled').first.click()
            expect(owner.locator('#selected')).to_contain_text('Ekotip')
            owner.click('#all')
            owner.click('#webToggle')
            owner.click('#webFlow')
            owner.wait_for_selector('#webResources')
            owner.screenshot(path=out/'resources.png')
            owner.click('#webDiet')
            owner.locator('#dietList button:enabled').last.click()
            owner.wait_for_selector('#selected')
            assert 'Kalıtsal' in owner.inner_text('#selected')
            owner.screenshot(path=out/'track.png')
            owner.click('#all')
            observer = page()
            observer.click('#join')
            observer.wait_for_selector('#waiting',state='hidden')
            assert observer.is_visible('#water')
            assert observer.is_hidden('#operate')
            assert owner.inner_text('#step')==observer.inner_text('#step')
            observer.click('#mode')
            observer.wait_for_selector('#flat')
            observer.screenshot(path=out/'map.png')
            observer.click('#mode')
            observer.wait_for_selector('#water')
            owner.click('#homeLink')
            owner.click('#manage')
            owner.wait_for_selector('#waiting',state='hidden')
            t = owner.inner_text('#step')
            owner.click('#pause')
            expect(observer.locator('#step')).not_to_have_text(t, timeout=12000)
            owner.click('#stop')
            expect(observer.locator('#watchStatus')).to_contain_text('Kaydedildi', timeout=20000)
            owner.click('#homeLink')
            owner.wait_for_selector('#resume')
            assert not errors, errors
            assert len(list(Path(tmp).glob('*.sqlite')))==1
            print('OK',owner.inner_text('footer'),flush=True)
            with owner.expect_popup() as tab:
                owner.click('#recordText')
            history = tab.value
            history.on('pageerror', lambda e:errors.append(str(e)))
            history.wait_for_selector('#numbers b')
            assert history.input_value('#step') == str(http.session.status['step'])
            assert history.locator('#open').is_hidden()
            history.click('#previous')
            expect(history.locator('#step')).to_have_value(str(http.session.status['step']-1))
            history.close()
            with owner.expect_popup() as tab:
                owner.click('nav a[href="/Av-Anlari.html"]')
            replay = tab.value
            replay.on('pageerror', lambda e:errors.append(str(e)))
            replay.click('#lock',timeout=10000)
            expect(replay.locator('#step')).to_have_text('77.618. adım')
            expect(replay.locator('.tag:visible')).to_have_count(3)
            replay.close()
            with owner.expect_popup() as tab:
                owner.click('nav a:last-child')
            tab.value.wait_for_load_state()
            assert 'Kim kimi yedi?' in tab.value.inner_text('body')
            tab.value.click('#shared')
            assert tab.value.locator('#hunt option').count()==1
            tab.value.click('#chosen')
            assert ' + ' in tab.value.inner_text('#scope')
            tab.value.click('#all')
            assert tab.value.locator('#hunt option').count()==240
            tab.value.close()
            # A missing WebGL context must leave the real positions and controls usable.
            last_step = http.session.status['step']
            observer.add_init_script("""const ctx=HTMLCanvasElement.prototype.getContext
                HTMLCanvasElement.prototype.getContext=function(k,...args){
                  return k.startsWith('webgl')?null:ctx.call(this,k,...args)
                }""")
            observer.reload()
            observer.click('#resume')
            observer.wait_for_selector('#flat')
            assert observer.is_visible('#operate')
            assert observer.is_visible('#webPanel')
            assert http.session.status['start'] == last_step
            observer.click('#stop')
            expect(observer.locator('#watchStatus')).to_have_text('Kaydedildi',timeout=30000)
            assert not errors, errors
            print('History, results, resume and WebGL fallback OK')
        finally:
            browser.close()
            http.shutdown()
            s = http.session
            if s.worker:
                s.command(dict(op='stop', id=s.status['id']))
                s.worker.join(60)
            if errors:
                print(errors[:5])


if __name__ == '__main__':
    check()
