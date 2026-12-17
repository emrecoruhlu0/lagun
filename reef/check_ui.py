"""Playwright smoke + interaction tests. Run python -m reef.check_ui [--live-only]."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright
from .viewer import server_for
from .playback import Session, ROOT, REFERENCE, MATURE
from .model import Experiment


def check(browser, url, live, folder):
    page = browser.new_page(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('console', lambda line: errors.append(line.text) if line.type == 'error' else None)
    page.set_default_timeout(16000)
    page.goto(url)
    page.wait_for_load_state('networkidle')
    page.locator('#loading').wait_for(state='hidden')
    assert not errors, errors
    name = 'live' if live else 'replay'
    page.screenshot(path=folder/(name+'-start.png'), full_page=True)
    def click(k):
        page.locator('#'+k).click()
    def tick(step):
        page.wait_for_function("s=>document.getElementById('tick').innerText.replaceAll('.','')===String(s)", arg=step)
    def fit():
        return page.evaluate('document.body.scrollWidth<=innerWidth')
    assert fit()
    click('criteria')
    assert '1.200' in page.inner_text('#content')
    click('close')
    click('layers')
    assert 'Kurucu' in page.inner_text('#layers')
    click('layers')
    click('layers')
    click('familyTab')
    assert '#' in page.inner_text('#family')
    if page.locator('[data-animal]').count():
        old = page.inner_text('#family h2')
        page.locator('[data-animal]').first.click()
        assert old != page.inner_text('#family h2')
    page.screenshot(path=folder/(name+'-parent.png'),full_page=True)
    click('statsTab')
    if live:
        click('familyTab')
        if page.locator('#recent').is_enabled():click('recent')
        if not page.locator('#downloadGene').count():
            page.evaluate('()=>selectAnimal(at().pools[0].a[0][0])')
        with page.expect_download() as dl:
            click('downloadGene')
        blob=dl.value.path().read_bytes()
        click('breedFrom')
        page.locator('#g-0').fill('1.81')
        click('new')
        tick(0)
        click('settings')
        page.locator('#geneDetails summary').click()
        assert page.locator('#g-0').input_value()=='1.81'
        page.locator('#geneFile').set_input_files(dict(name='genome.json',mimeType='application/json',buffer=blob))
        page.wait_for_function("()=>document.getElementById('g-0').value!=='1.81'")
        click('baseGene')
        page.wait_for_function("()=>document.getElementById('geneFields').innerText.includes('#1 ·')")
        page.fill('#f-seed','777')
        page.fill('#f-contact','500')
        page.fill('#f-founder_energy','180')
        page.select_option('#f-mode','independent')
        page.check('#f-hunts')
        click('new')
        tick(0)
        page.wait_for_function("()=>document.getElementById('seed').innerText.includes('777')")
        assert page.inner_text('#total')=='58'
        click('next')
        tick(1)
        click('settings')
        click('save')
        page.locator('#notice').wait_for(state='visible')
        click('jump')
        tick(2)
        assert 'karışıyor' in page.inner_text('#phase')
        click('settings')
        click('load')
        tick(1)
        click('chapters')
        page.fill('#budget','8')
        page.locator('button[data-go=""]').click()
        tick(9)
        page.wait_for_function("()=>document.getElementById('play').getAttribute('aria-label')==='Oynat'")
        click('chapters')
        page.locator('button[data-go="egg"]').click()
        page.wait_for_function("()=>document.getElementById('play').getAttribute('aria-label')==='Oynat'")
        assert page.locator('#family h2').count()==1
        click('play')
        page.wait_for_function("()=>Number(document.getElementById('tick').innerText)>46")
        click('play')
        if REFERENCE.exists():
            page.select_option('#arm','random')
            page.wait_for_function("()=>document.getElementById('seed').innerText.includes('122')")
            tick(35999)
        if MATURE.exists():
            click('settings')
            click('mature')
            tick(100000)
            assert page.inner_text('#gen')=='98'
            assert page.inner_text('#total')=='169'
            click('next')
            tick(100001)
    else:
        tick(35999)
        click('chapters')
        page.get_by_text('İlk yumurta · ebeveynler', exact=True).click()
        tick(462)
        assert '#59' in page.inner_text('#family h2')
        assert page.locator('.relations .relative').count()==2
        click('statsTab')
        click('jump')
        tick(36000)
        click('ancestry')
        assert 'Yalnız batı' in page.inner_text('#content')
        click('close')
        click('chapters')
        page.get_by_text('İlk türleşme doğrulaması', exact=True).click()
        tick(39000)
        assert page.inner_text('#verdict')=='Modelde türleşme'
        assert '257' in page.inner_text('#between')
        click('compare')
        page.wait_for_selector('button[data-arm=random]')
        page.locator('button[data-arm=random]').click()
        tick(48000)
        assert page.locator('#arm').input_value()=='random'
        page.select_option('#arm','linked')
        page.wait_for_function("()=>document.getElementById('arm').value==='linked'&&arm==='linked'")
        page.locator('#seek').fill('40000')
        tick(40000)
        page.screenshot(path=folder/'isolation.png', full_page=True)
        click('settings')
        click('close')
        click('reset')
        tick(0)
        click('play')
        page.wait_for_function("()=>document.getElementById('tick').textContent!=='0'")
        click('play')
        page.locator('#seek').fill('35999')
        tick(35999)
    for width,height in [(1280,720),(1024,768),(390,844)]:
        page.set_viewport_size({'width':width,'height':height})
        page.wait_for_timeout(120)
        page.screenshot(path=folder/f'{name}-{width}.png',full_page=True)
        assert fit(),width
    assert not errors,errors
    page.close()
    print(name,'passed',flush=True)


def check_channel(browser, folder):
    page=browser.new_page(viewport={'width':1440, 'height':900},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto((ROOT.parent/'Bogaz-Gecit.html').as_uri())
    page.wait_for_load_state('networkidle')
    page.locator('#loading').wait_for(state='hidden')
    assert page.locator('#arm').input_value()=='channel'
    assert page.locator('#arm option').count()==4
    assert '120' in page.inner_text('#seed')
    page.locator('#jump').click()
    assert 'Kısmi' in page.inner_text('#phase')
    page.locator('#seek').fill('54000')
    assert page.inner_text('#tick')=='54.000'
    page.screenshot(path=folder/'gecit.png',full_page=True)
    page.locator('#compare').click()
    page.locator('button[data-arm=full_any]').click()
    page.wait_for_function("()=>arm==='full_any'&&!working")
    assert 'karışıyor' in page.inner_text('#phase')
    assert not errors,errors
    page.close()
    print('channel passed',flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--live-only', action='store_true')
    args=parser.parse_args()
    folder=ROOT/'experiments/ui'
    folder.mkdir(exist_ok=True)
    with TemporaryDirectory() as saves, sync_playwright() as p, server_for(Session(folder=saves)) as srv:
        thread=Thread(target=srv.serve_forever,daemon=True)
        thread.start()
        browser=p.chromium.launch(headless=True)
        try:
            check(browser,f'http://127.0.0.1:{srv.server_port}/',True,folder)
            if not args.live_only:
                check(browser,(ROOT.parent/'Bogaz.html').as_uri(),False,folder)
                if (ROOT.parent/'Bogaz-Gecit.html').exists():
                    check_channel(browser, folder)
        finally:
            browser.close()
            srv.shutdown()
            thread.join()


if __name__=='__main__':
    main()
